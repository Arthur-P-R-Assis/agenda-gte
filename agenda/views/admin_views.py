# =============================================================================
# admin_views.py — SOMENTE o que mudou. Substitua cada função pelo mesmo nome.
# Funções NÃO listadas aqui ficam como estão.
#
# 1) Imports: acrescente no topo
#       import copy
#       from collections import defaultdict
#    (todos os outros imports continuam; nenhum deixou de ser usado)
#
# 2) Helpers NOVOS (cole acima de atribuicoes_equipe): _resolver_atribuicoes,
#    _sincronizar_admin, _int_ou_none, _tutoriais_leves, _ids_da_ordem
#
# 3) tutorial_criar: troque `if not categorias.exists():` por
#    `if not categorias:`  (avalia o queryset uma vez e reaproveita o cache
#    na renderização — 1 query a menos; o tipo do contexto não muda)
# =============================================================================


# ---------------------------------------------------------------- helpers ---

def _resolver_atribuicoes(nomes):
    """Atribuições únicas para os nomes dados (cria as que faltam).
    1 SELECT em lote; get_or_create só para nomes sem match exato — assim a
    collation case-insensitive do SQL Server nunca gera INSERT duplicado."""
    limpos = list(dict.fromkeys(n.strip() for n in nomes if n and n.strip()))
    if not limpos:
        return []
    existentes = {a.nome: a for a in Atribuicao.objects.filter(nome__in=limpos)}
    resultado = {}
    for nome in limpos:
        obj = existentes.get(nome) or Atribuicao.objects.get_or_create(nome=nome)[0]
        resultado[obj.pk] = obj
    return list(resultado.values())


def _sincronizar_admin(funcionario, is_admin):
    """Aplica is_staff/is_superuser no usuário vinculado só se algo mudou."""
    user_obj = getattr(funcionario, "user", None)
    if user_obj and (user_obj.is_staff != is_admin or user_obj.is_superuser != is_admin):
        user_obj.is_staff = is_admin
        user_obj.is_superuser = is_admin
        user_obj.save(update_fields=["is_staff", "is_superuser"])


def _int_ou_none(valor):
    return int(valor) if valor and str(valor).isdigit() else None


def _tutoriais_leves():
    """Todos os módulos ordenados, SEM carregar os JSONs pesados (guia/simulador)."""
    return list(TutorialModulo.objects.only("id", "numero", "ativo").order_by("numero", "id"))


def _ids_da_ordem(raw):
    raw = (raw or "").strip()
    try:
        if raw.startswith("["):
            return [int(x) for x in json.loads(raw)]
        return [int(x) for x in raw.split(",") if x.strip().isdigit()]
    except (ValueError, TypeError):
        return []


# ------------------------------------------------------- atribuições/equipe ---

@login_required(login_url="login")
def atribuicoes_equipe(request):
    """
    Mapa de atribuições (Por pessoa / Por atribuição + Busca Unificada).
    3 queries (era 5): funcionários + M2M, e atribuições. Os responsáveis de
    cada atribuição saem dos próprios funcionários já carregados.
    """
    funcionarios = list(
        Funcionario.objects.filter(ativo=True)
        .exclude(cargo__icontains="Tecsystem")
        .exclude(nome__iexact="GTE")
        .order_by("nome")
        .prefetch_related(
            Prefetch("atribuicoes", queryset=Atribuicao.objects.order_by("nome"))
        )
    )
    atribuicoes = list(Atribuicao.objects.order_by("nome"))

    pessoas = []
    responsaveis_por_atrib = defaultdict(list)  # preserva a ordem alfabética dos funcionários
    for f in funcionarios:
        turno_label = f.get_turno_display()
        iniciais = _iniciais_mapa(f.nome)
        cargo = f.cargo or "Membro GTE"
        nomes = []
        for a in f.atribuicoes.all():
            nomes.append(a.nome)
            responsaveis_por_atrib[a.pk].append({
                "nome": f.nome,
                "turno": f.turno,
                "turno_label": turno_label,
                "iniciais": iniciais,
            })
        pessoas.append({
            "pk": f.pk,
            "nome": f.nome,
            "cargo": cargo,
            "turno": f.turno,
            "turno_label": turno_label,
            "iniciais": iniciais,
            "atribuicoes": nomes,
            "qtd": len(nomes),
            "search_perfil": _normalizar_busca(f.nome, cargo, turno_label),
            "search": _normalizar_busca(f.nome, cargo, turno_label, *nomes),
        })

    cards_atribuicao = []
    for a in atribuicoes:
        responsaveis = responsaveis_por_atrib.get(a.pk, [])
        cards_atribuicao.append({
            "pk": a.pk,
            "nome": a.nome,
            "responsaveis": responsaveis,
            "qtd": len(responsaveis),
            "search_nome": _normalizar_busca(a.nome),
            "search": _normalizar_busca(
                a.nome,
                *[r["nome"] for r in responsaveis],
                *[r["turno_label"] for r in responsaveis],
            ),
        })

    contexto = {
        "pessoas": pessoas,
        "atribuicoes": cards_atribuicao,
        "total_membros": len(pessoas),
        "total_atribuicoes": len(cards_atribuicao),
        "query": request.GET.get("q", "").strip(),
        "pagina_atual": "atribuicoes",
        "e_admin": e_administrador(request.user),
    }
    return render(request, "agenda/atribuicoes.html", contexto)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_atribuicao(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        funcionario.cargo = request.POST.get("cargo", "").strip()
        funcionario.atribuicoes.set(
            _resolver_atribuicoes(request.POST.get("atribuicoes", "").split(","))
        )
        funcionario.save()

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Atribuições de Funcionário",
            f"Atualizou as atribuições/cargo de {funcionario.nome}"
        )
        return redirect(f"{reverse('atribuicoes_equipe')}#pessoa-{funcionario.pk}")

    todas_atribuicoes = Atribuicao.objects.values_list("nome", flat=True).order_by("nome")

    contexto = {
        "funcionario": funcionario,
        "atribuicoes_atuais_str": ", ".join(funcionario.lista_atribuicoes),
        "atribuicoes_sugeridas": list(todas_atribuicoes)
    }

    return render(request, "agenda/atribuicao_form.html", contexto)


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def gerenciar_atribuicoes(request):
    """View para o Administrador criar, editar, vincular servidores e excluir tags globais de Atribuição"""
    if request.method != "POST":
        return redirect("painel_admin")

    acao = request.POST.get("acao")

    if acao == "criar":
        nome = request.POST.get("nome", "").strip()
        if nome:
            _, criada = Atribuicao.objects.get_or_create(nome=nome)
            if criada:
                registrar_log(request.user, LogSistema.ACTION_CRIACAO, "Atribuição Global", f"Criou a atribuição '{nome}'")
                messages.success(request, f"Atribuição '{nome}' criada com sucesso!")

    elif acao == "editar":
        atribuicao_id = request.POST.get("atribuicao_id")
        novo_nome = request.POST.get("novo_nome", "").strip()
        if atribuicao_id and novo_nome:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            nome_antigo = atrib.nome
            # nome é unique: sem esta checagem, renomear para um nome existente dava erro 500
            if Atribuicao.objects.exclude(pk=atrib.pk).filter(nome=novo_nome).exists():
                messages.error(request, f"Já existe uma atribuição chamada '{novo_nome}'.")
            else:
                atrib.nome = novo_nome
                atrib.save()
                registrar_log(request.user, LogSistema.ACTION_EDICAO, "Atribuição Global", f"Renomeou atribuição '{nome_antigo}' para '{novo_nome}'")
                messages.success(request, f"Atribuição '{nome_antigo}' renomeada para '{novo_nome}' em todos os funcionários!")

    elif acao == "vincular_funcionarios":
        atribuicao_id = request.POST.get("atribuicao_id")
        if atribuicao_id:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            func_ids = [int(fid) for fid in request.POST.getlist("funcionarios") if fid.isdigit()]
            validos = list(Funcionario.objects.filter(pk__in=func_ids).values_list("pk", flat=True))
            atrib.funcionarios.set(validos)
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Atribuição Global",
                f"Atualizou os servidores vinculados à atribuição '{atrib.nome}' ({len(validos)} servidor(es))"
            )
            messages.success(request, f"Servidores da atribuição '{atrib.nome}' atualizados com sucesso!")

    elif acao == "excluir":
        atribuicao_id = request.POST.get("atribuicao_id")
        if atribuicao_id:
            atrib = get_object_or_404(Atribuicao, pk=atribuicao_id)
            nome = atrib.nome
            atrib.delete()
            registrar_log(request.user, LogSistema.ACTION_EXCLUSAO, "Atribuição Global", f"Excluiu a atribuição '{nome}'")
            messages.success(request, f"Atribuição '{nome}' excluída do sistema.")

    return redirect(f"{reverse('painel_admin')}#atribuicoes")


# ------------------------------------------------------------ painel_admin ---

@user_passes_test(e_administrador, login_url="login")
def painel_admin(request):
    logs = list(
        LogSistema.objects.select_related("usuario").order_by("-id")[:50]
    )

    funcionarios = list(
        Funcionario.objects.annotate(
            prioridade=Case(
                When(nome__iexact="GTE", then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        ).order_by("prioridade", "nome")
    )

    tipos_atividades = list(TipoAtividade.objects.order_by("nome"))

    # Sem Count()/GROUP BY: a contagem sai do prefetch (que o template já usa).
    # only("id", "nome") — o template só lê pk e nome dos vinculados.
    todas_atribuicoes = list(
        Atribuicao.objects.order_by("nome").prefetch_related(
            Prefetch("funcionarios", queryset=Funcionario.objects.only("id", "nome"))
        )
    )
    for atrib in todas_atribuicoes:
        atrib.qtd_funcionarios = len(atrib.funcionarios.all())

    funcionarios_atribuiveis = [
        f for f in funcionarios
        if f.ativo and f.nome.upper() != "GTE" and "tecsystem" not in (f.cargo or "").lower()
    ]

    hoje = timezone.localdate()
    primeiro_dia, ultimo_dia = limites_mes(hoje.replace(day=1))

    garantir_opcoes_padrao()
    opcoes_assessoramento = list(OpcaoAssessoramento.objects.order_by("ordem", "nome"))
    respostas_assessoramento_mes = list(
        RespostaAssessoramento.objects.filter(data__range=(primeiro_dia, ultimo_dia))
        .select_related("usuario")
        .order_by("-data", "-criado_em")
    )

    garantir_tutoriais_iniciais()
    tutoriais_admin = [
        {
            "obj": mod,
            "qtd_passos": len((mod.guia or {}).get("passos", [])),
            "qtd_etapas": len((mod.simulador or {}).get("etapas", [])),
        }
        for mod in TutorialModulo.objects.select_related("categoria").order_by("numero", "id")
    ]
    # O template faz `cat.tutoriais.count` por categoria (N+1). Com este prefetch
    # leve (só id/categoria) o .count() usa o cache — 1 query em vez de N.
    categorias_tutoriais = list(
        CategoriaTutorial.objects.order_by("ordem", "id").prefetch_related(
            Prefetch("tutoriais", queryset=TutorialModulo.objects.only("id", "categoria"))
        )
    )

    mensagens_assessoramento = [
        m for m in messages.get_messages(request)
        if "assessoramento" in (m.extra_tags or "").split()
    ]

    contexto = {
        "logs": logs,
        "funcionarios": funcionarios,
        "funcionarios_atribuiveis": funcionarios_atribuiveis,
        "tipos_atividades": tipos_atividades,
        "atribuicoes": todas_atribuicoes,
        "total_funcionarios": len(funcionarios),
        "total_atribuicoes": len(todas_atribuicoes),
        "opcoes_origem": [o for o in opcoes_assessoramento if o.categoria == OpcaoAssessoramento.CATEGORIA_ORIGEM],
        "opcoes_demanda": [o for o in opcoes_assessoramento if o.categoria == OpcaoAssessoramento.CATEGORIA_DEMANDA],
        "respostas_assessoramento_mes": respostas_assessoramento_mes,
        "total_respostas_assessoramento": len(respostas_assessoramento_mes),
        "mensagens_assessoramento": mensagens_assessoramento,
        "tutoriais_admin": tutoriais_admin,
        "categorias_tutoriais": categorias_tutoriais,
        "pagina_atual": "painel_admin",
    }
    return render(request, "agenda/painel/painel_admin.html", contexto)


# ------------------------------------------------------------- tutoriais ---

def _reordenar_tutoriais_ativos_primeiro(modulos_ordenados=None):
    """Mantém os módulos ativos numerados em sequência (1, 2, 3...) e os ocultos ao final.
    1 query leve (era 2 queries carregando os JSONs inteiros)."""
    if modulos_ordenados is None:
        modulos_ordenados = _tutoriais_leves()
    ativos = [m for m in modulos_ordenados if m.ativo]
    ocultos = [m for m in modulos_ordenados if not m.ativo]

    alterados = []
    for pos, m in enumerate(ativos + ocultos, start=1):
        if m.numero != pos:
            m.numero = pos
            alterados.append(m)
    if alterados:
        TutorialModulo.objects.bulk_update(alterados, ["numero"])


def _gerar_slug_unico_tutorial(base_texto, instance_pk=None):
    """1 query (era 1 exists() por tentativa de sufixo)."""
    base = slugify(base_texto) or "modulo"
    qs = TutorialModulo.objects.filter(slug__startswith=base)
    if instance_pk:
        qs = qs.exclude(pk=instance_pk)
    usados = set(qs.values_list("slug", flat=True))

    slug, contador = base, 2
    while slug in usados:
        slug = f"{base}-{contador}"
        contador += 1
    return slug


@user_passes_test(e_administrador, login_url="login")
@require_POST
@transaction.atomic
def gerenciar_tutoriais_admin(request):
    acao = request.POST.get("acao")
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    url_destino = f"{reverse('painel_admin')}#tutoriais"

    # garantir_tutoriais_iniciais() removido daqui: painel_admin já semeia antes
    # de renderizar qualquer botão que dispare estas ações.

    if acao == "reordenar":
        ids = _ids_da_ordem(request.POST.get("ordem_ids"))
        if ids:
            todos = _tutoriais_leves()  # 1 query (eram 2, com JSON completo)
            mapa = {m.pk: m for m in todos}
            vistos = set(ids)
            ordenados = [mapa[pk] for pk in dict.fromkeys(ids) if pk in mapa]  # sem duplicados
            restantes = [m for m in todos if m.pk not in vistos]
            _reordenar_tutoriais_ativos_primeiro(ordenados + restantes)

        if is_ajax:
            return JsonResponse({"ok": True})
        messages.success(request, "Ordem dos módulos atualizada.")

    elif acao in ("subir", "descer"):
        modulo = get_object_or_404(TutorialModulo.objects.only("id"), pk=request.POST.get("modulo_id"))
        todos = _tutoriais_leves()
        idx = next((i for i, m in enumerate(todos) if m.pk == modulo.pk), None)
        if idx is not None:
            alvo_idx = idx - 1 if acao == "subir" else idx + 1
            if 0 <= alvo_idx < len(todos):
                todos[idx], todos[alvo_idx] = todos[alvo_idx], todos[idx]
                _reordenar_tutoriais_ativos_primeiro(todos)
                if not is_ajax:
                    messages.success(request, "Ordem dos módulos atualizada.")
        if is_ajax:
            return JsonResponse({"ok": True})

    elif acao == "alternar":
        modulo = get_object_or_404(TutorialModulo.objects.only("id", "titulo", "ativo"), pk=request.POST.get("modulo_id"))
        modulo.ativo = not modulo.ativo
        modulo.save(update_fields=["ativo"])
        _reordenar_tutoriais_ativos_primeiro()
        estado = "exibido" if modulo.ativo else "ocultado"
        messages.success(request, f'Módulo "{modulo.titulo}" {estado}.')
        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Tutorial",
            f"{estado.capitalize()} o módulo '{modulo.titulo}'",
        )

    elif acao == "duplicar":
        orig = get_object_or_404(TutorialModulo, pk=request.POST.get("modulo_id"))
        proximo_num = (TutorialModulo.objects.aggregate(Max("numero"))["numero__max"] or 0) + 1
        copia = TutorialModulo.objects.create(
            numero=proximo_num,
            slug=_gerar_slug_unico_tutorial(f"{orig.slug}-copia"),
            titulo=f"{orig.titulo} (Cópia)",
            subtitulo=orig.subtitulo,
            resumo=orig.resumo,
            categoria=orig.categoria,
            icone=orig.icone,
            nivel=orig.nivel,
            tempo_estimado=orig.tempo_estimado,
            tags=list(orig.tags or []),
            guia=copy.deepcopy(orig.guia or {}),
            simulador=copy.deepcopy(orig.simulador or {}),
            ativo=False,
        )
        _reordenar_tutoriais_ativos_primeiro()
        messages.success(request, f'Cópia criada como "{copia.titulo}" (oculta até você revisar).')
        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Tutorial",
            f"Duplicou o módulo '{orig.titulo}'",
        )

    elif acao == "excluir":
        modulo = get_object_or_404(TutorialModulo.objects.only("id", "titulo"), pk=request.POST.get("modulo_id"))
        titulo = modulo.titulo
        modulo.delete()
        _reordenar_tutoriais_ativos_primeiro()
        messages.success(request, f'Módulo "{titulo}" excluído.')
        registrar_log(
            request.user,
            LogSistema.ACTION_EXCLUSAO,
            "Tutorial",
            f"Excluiu o módulo '{titulo}'",
        )

    elif acao == "criar_categoria":
        nome = (request.POST.get("nome") or "").strip()
        icone = (request.POST.get("icone") or "bi-folder").strip()
        if not nome:
            messages.error(request, "Informe o nome da categoria.")
        elif CategoriaTutorial.objects.filter(nome__iexact=nome).exists():
            messages.error(request, "Já existe uma categoria com esse nome.")
        else:
            ordem = (CategoriaTutorial.objects.aggregate(Max("ordem"))["ordem__max"] or 0) + 1
            CategoriaTutorial.objects.create(nome=nome, slug=slugify(nome), icone=icone, ordem=ordem)
            messages.success(request, f'Categoria "{nome}" criada.')
            registrar_log(
                request.user,
                LogSistema.ACTION_CRIACAO,
                "Categoria de Tutorial",
                f"Criou a categoria '{nome}'",
            )

    elif acao == "editar_categoria":
        cat = get_object_or_404(CategoriaTutorial, pk=request.POST.get("categoria_id"))
        nome = (request.POST.get("nome") or "").strip()
        icone = (request.POST.get("icone") or "bi-folder").strip()
        if not nome:
            messages.error(request, "Informe o nome da categoria.")
        elif CategoriaTutorial.objects.exclude(pk=cat.pk).filter(nome__iexact=nome).exists():
            messages.error(request, "Já existe outra categoria com esse nome.")
        else:
            cat.nome = nome
            cat.slug = slugify(nome)
            cat.icone = icone
            cat.save()
            messages.success(request, f'Categoria "{nome}" atualizada.')
            registrar_log(
                request.user,
                LogSistema.ACTION_EDICAO,
                "Categoria de Tutorial",
                f"Editou a categoria '{nome}'",
            )

    elif acao == "excluir_categoria":
        cat = get_object_or_404(CategoriaTutorial, pk=request.POST.get("categoria_id"))
        if cat.tutoriais.exists():
            messages.error(
                request,
                f'Não é possível excluir "{cat.nome}" porque existem módulos vinculados a ela.',
            )
        else:
            nome = cat.nome
            cat.delete()
            messages.success(request, f'Categoria "{nome}" excluída.')
            registrar_log(
                request.user,
                LogSistema.ACTION_EXCLUSAO,
                "Categoria de Tutorial",
                f"Excluiu a categoria '{nome}'",
            )

    return redirect(url_destino)


# ----------------------------------------------------------- funcionários ---

@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def adicionar_funcionario(request):
    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        cargo = request.POST.get("cargo", "").strip()
        turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        atribuicoes_raw = request.POST.get("atribuicoes", "").strip()
        is_admin = request.POST.get("is_admin") == "on"

        func = Funcionario.objects.create(
            nome=nome,
            cargo=cargo,
            turno=turno,
            dia_aniversario=_int_ou_none(request.POST.get("dia_aniversario")),
            mes_aniversario=_int_ou_none(request.POST.get("mes_aniversario")),
        )

        if atribuicoes_raw:
            func.atribuicoes.set(_resolver_atribuicoes(atribuicoes_raw.split(",")))

        _sincronizar_admin(func, is_admin)

        registrar_log(
            request.user,
            LogSistema.ACTION_CRIACAO,
            "Funcionário",
            f"Cadastrou o funcionário '{func.nome}' ({func.cargo})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"titulo": "Cadastrar Funcionário"})


@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def editar_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)

    if request.method == "POST":
        funcionario.nome = request.POST.get("nome", "").strip()
        funcionario.cargo = request.POST.get("cargo", "").strip()
        funcionario.turno = request.POST.get("turno", Funcionario.TURNO_INTEGRAL)
        funcionario.dia_aniversario = _int_ou_none(request.POST.get("dia_aniversario"))
        funcionario.mes_aniversario = _int_ou_none(request.POST.get("mes_aniversario"))
        funcionario.ativo = request.POST.get("ativo") == "on"

        is_admin = request.POST.get("is_admin") == "on"
        funcionario.save()
        _sincronizar_admin(funcionario, is_admin)

        registrar_log(
            request.user,
            LogSistema.ACTION_EDICAO,
            "Funcionário",
            f"Editou o cadastro do funcionário '{funcionario.nome}' (Admin: {is_admin})"
        )
        return redirect(f"{reverse('painel_admin')}#funcionarios")

    return render(request, "agenda/painel/funcionario_form.html", {"funcionario": funcionario, "titulo": "Editar Funcionário"})


# --------------------------------------------------------------- calendário ---

@user_passes_test(e_administrador, login_url="login")
@transaction.atomic
def importar_calendario_texto(request):
    if request.method != "POST":
        return redirect("painel_admin")

    destino = f"{reverse('painel_admin')}#calendario"
    ano = request.POST.get("ano")
    texto_calendario = request.POST.get("texto_calendario", "").strip()

    if not ano or not texto_calendario:
        messages.error(request, "Preencha o ano e cole o texto gerado pela IA.")
        return redirect(destino)

    try:
        ano_letivo = int(ano)
    except ValueError:
        messages.error(request, "O ano fornecido é inválido.")
        return redirect(destino)

    tipo_feriado = TipoAtividade.objects.get_or_create(nome="Feriado")[0]
    tipo_recesso = TipoAtividade.objects.get_or_create(nome="Férias/Recesso")[0]
    tipo_evento = TipoAtividade.objects.get_or_create(nome="Evento Escolar")[0]
    tipos = {
        "feriado": tipo_feriado,
        "recesso": tipo_recesso,
        "férias/recesso": tipo_recesso,
        "ferias/recesso": tipo_recesso,
        "evento escolar": tipo_evento,
    }

    # 1) Interpreta tudo em memória ANTES de tocar no banco.
    #    (Antes: o DELETE do ano rodava primeiro; texto inválido apagava o
    #    calendário existente e ainda fazia commit.)
    parseados = []
    for linha in texto_calendario.splitlines():
        partes = [p.strip() for p in linha.split("|")]
        if len(partes) == 3:
            dt_ini_str, tipo_str, descricao = partes
            dt_fim_str = None
        elif len(partes) == 4:
            dt_ini_str, dt_fim_str, tipo_str, descricao = partes
        else:
            continue

        try:
            data_inicio = datetime.strptime(dt_ini_str, "%Y-%m-%d").date()
            data_fim = datetime.strptime(dt_fim_str, "%Y-%m-%d").date() if dt_fim_str else None
        except ValueError as exc:
            logger.warning("Linha do calendário ignorada '%s': %s", linha, exc)
            continue

        if data_fim and data_fim < data_inicio:  # bulk_create não roda clean()
            logger.warning("Linha do calendário ignorada (fim < início): '%s'", linha)
            continue

        parseados.append((data_inicio, data_fim, tipos.get(tipo_str.lower(), tipo_feriado), descricao))

    if not parseados:
        messages.warning(request, "Nenhum evento válido foi reconhecido no texto fornecido.")
        return redirect(destino)

    # 2) Só agora substitui o ano.
    Atividade.objects.filter(
        funcionario__isnull=True,
        data_inicio__year=ano_letivo,
        tipo__nome__in=["Feriado", "Férias/Recesso", "Evento Escolar"],
    ).delete()

    # 3) Dedupe só contra o intervalo de datas importado (antes: tabela inteira).
    datas = [p[0] for p in parseados]
    existentes = set(
        Atividade.objects.filter(
            funcionario__isnull=True,
            tipo_id__in=list({t.pk for t in tipos.values()}),
            data_inicio__range=(min(datas), max(datas)),
        ).values_list("data_inicio", "tipo_id", "descricao")
    )

    novos = []
    for data_inicio, data_fim, tipo_obj, descricao in parseados:
        chave = (data_inicio, tipo_obj.pk, descricao)
        if chave in existentes:
            continue
        existentes.add(chave)
        novos.append(Atividade(
            funcionario=None,
            data_inicio=data_inicio,
            data_fim=data_fim,
            tipo=tipo_obj,
            descricao=descricao,
        ))

    Atividade.objects.bulk_create(novos)
    contador_criados = len(novos)

    registrar_log(
        request.user,
        LogSistema.ACTION_CRIACAO,
        "Calendário Escolar",
        f"Importou via texto o calendário de {ano} ({contador_criados} registos gerados)"
    )

    if contador_criados == 0:
        messages.warning(request, "Nenhum evento válido foi reconhecido no texto fornecido.")
    else:
        messages.success(request, f"Calendário importado com sucesso! {contador_criados} eventos gerados na agenda.")

    return redirect(destino)