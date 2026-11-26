(() => {
    const params = new URLSearchParams(window.location.search);
    const turmaId = params.get('turma_id');
    const etapa = params.get('etapa');
    const token = localStorage.getItem('token');
    const estado = document.getElementById('diagnostico-estado');
    if (!token) {
        window.location.replace('/login.html');
        return;
    }
    if (!turmaId || !/^\d+$/.test(turmaId) || !['pre', 'pos'].includes(etapa)) {
        estado.textContent = 'Escolha um diagnóstico na página da turma.';
        return;
    }

    const url = `${API_BASE_URL}/api/aluno/turmas/${turmaId}/diagnosticos/${etapa}`;
    const form = document.getElementById('diagnostico-form');
    const erro = document.getElementById('diagnostico-erro');
    const aviso = document.getElementById('diagnostico-envio-aviso');
    const anterior = document.getElementById('diagnostico-anterior');
    const avancar = document.getElementById('diagnostico-avancar');
    const progresso = document.getElementById('diagnostico-progresso');
    const enunciado = document.getElementById('diagnostico-enunciado');
    const opcoes = document.getElementById('diagnostico-opcoes');
    const titulo = etapa === 'pre' ? 'Diagnóstico inicial' : 'Diagnóstico final';
    let questoes = [];
    let versao;
    let indice = 0;
    const respostas = [];

    document.getElementById('diagnostico-titulo').textContent = titulo;
    document.getElementById('diagnostico-voltar').href = `/turma-aluno.html?turma_id=${turmaId}`;

    async function pedir(opcoes = {}) {
        const resp = await fetch(url, {
            ...opcoes,
            headers: {
                'Content-Type': 'application/json',
                Authorization: `Bearer ${token}`
            }
        });
        if (resp.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.replace('/login.html');
        }
        const dados = await resp.json();
        if (!resp.ok) throw new Error(dados.erro || 'Não foi possível acessar o diagnóstico.');
        return dados;
    }

    function mostrarEntrega() {
        form.hidden = true;
        estado.textContent = 'Diagnóstico entregue. Seu professor pode acompanhar o resultado.';
        document.getElementById('diagnostico-voltar').focus();
    }

    function mostrarQuestao() {
        const questao = questoes[indice];
        document.getElementById('diagnostico-progresso-texto').textContent = `Questão ${indice + 1} de ${questoes.length}`;
        document.getElementById('diagnostico-tema').textContent = questao.tema;
        progresso.max = questoes.length;
        progresso.value = indice + 1;
        enunciado.textContent = questao.enunciado;
        opcoes.replaceChildren();

        questao.opcoes.forEach((texto, valor) => {
            const rotulo = document.createElement('label');
            const radio = document.createElement('input');
            radio.type = 'radio';
            radio.name = 'opcao';
            radio.value = valor;
            radio.required = true;
            radio.checked = respostas[indice] === valor;
            radio.addEventListener('change', () => {
                respostas[indice] = valor;
            });
            rotulo.append(radio, document.createTextNode(texto));
            opcoes.append(rotulo);
        });
        const ultima = indice + 1 === questoes.length;
        aviso.hidden = !ultima;
        anterior.disabled = indice === 0;
        avancar.textContent = ultima ? 'Enviar diagnóstico' : 'Próxima questão';
        erro.textContent = '';
    }

    anterior.addEventListener('click', () => {
        indice -= 1;
        mostrarQuestao();
        enunciado.focus();
    });

    form.addEventListener('submit', async event => {
        event.preventDefault();
        respostas[indice] = Number(new FormData(form).get('opcao'));
        if (indice + 1 < questoes.length) {
            indice += 1;
            mostrarQuestao();
            enunciado.focus();
            return;
        }

        anterior.disabled = true;
        avancar.disabled = true;
        avancar.textContent = 'Enviando…';
        erro.textContent = '';
        try {
            await pedir({ method: 'POST', body: JSON.stringify({ versao, respostas }) });
            mostrarEntrega();
        } catch (falha) {
            erro.textContent = falha instanceof TypeError
                ? 'Falha de conexão. Tente enviar novamente.' : falha.message;
        } finally {
            anterior.disabled = false;
            avancar.disabled = false;
            avancar.textContent = 'Enviar diagnóstico';
        }
    });

    async function iniciar() {
        try {
            const dados = await pedir();
            if (dados.status === 'entregue') {
                mostrarEntrega();
                return;
            }
            questoes = dados.questoes;
            versao = dados.versao;
            estado.textContent = 'Marque uma opção por questão.';
            form.hidden = false;
            mostrarQuestao();
        } catch (falha) {
            estado.textContent = falha instanceof TypeError
                ? 'Falha de conexão. Atualize a página para tentar de novo.' : falha.message;
        }
    }

    iniciar();
})();
