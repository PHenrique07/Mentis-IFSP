document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    const visitante = document.getElementById('acesso-visitante');
    const entrarVisitante = document.getElementById('entrar-visitante');
    const statusVisitante = document.getElementById('visitante-status');
    const urlVisitante = API_BASE_URL + '/login/visitante';

    async function iniciarSessao(url, opcoes) {
        const resposta = await fetch(url, opcoes);
        const dados = await resposta.json();
        if (!resposta.ok) throw new Error(dados.erro || 'Não foi possível entrar.');
        localStorage.setItem('token', dados.token);
        localStorage.setItem('user', JSON.stringify(dados.usuario));
        window.location.href = dados.usuario.tipo === 'professor' ? 'painel-professor.html' : 'home.html';
    }

    loginForm.addEventListener('submit', async event => {
        event.preventDefault();
        try {
            await iniciarSessao(API_BASE_URL + '/login', {
                method: 'POST',
                credentials: 'include',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: document.getElementById('loginEmail').value,
                    senha: document.getElementById('loginPassword').value,
                    perfil: loginForm.dataset.perfil
                })
            });
        } catch (erro) {
            alert(erro instanceof TypeError ? 'Não foi possível conectar ao servidor.' : erro.message);
        }
    });

    async function verificarVisitante() {
        try {
            const resposta = await fetch(urlVisitante, { cache: 'no-store' });
            if (!resposta.ok || !(await resposta.json()).disponivel) return;
            visitante.dataset.disponivel = 'true';
            visitante.hidden = !loginForm.classList.contains('active') || loginForm.dataset.perfil === 'professor';
        } catch {
            // A entrada com e-mail continua disponível.
        }
    }

    entrarVisitante.addEventListener('click', async () => {
        entrarVisitante.disabled = true;
        statusVisitante.textContent = '';
        try {
            await iniciarSessao(urlVisitante, { method: 'POST' });
        } catch (erro) {
            statusVisitante.textContent = erro instanceof TypeError ? 'Não foi possível conectar ao servidor.' : erro.message;
            entrarVisitante.disabled = false;
        }
    });

    verificarVisitante();
});
