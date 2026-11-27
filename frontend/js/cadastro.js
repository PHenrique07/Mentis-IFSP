document.addEventListener('DOMContentLoaded', () => {
    const registerForm = document.getElementById('registerForm');

    if (registerForm) {
        const perfis = registerForm.querySelectorAll('[name="userType"]');
        const camposAluno = document.getElementById('cadastro-aluno');
        const acessoProfessor = document.getElementById('cadastro-professor');

        function atualizarPerfil() {
            const professor = registerForm.querySelector('[name="userType"]:checked').value === 'professor';
            camposAluno.hidden = professor;
            camposAluno.disabled = professor;
            acessoProfessor.hidden = !professor;
        }

        perfis.forEach(perfil => perfil.addEventListener('change', atualizarPerfil));
        atualizarPerfil();

        registerForm.addEventListener('submit', async function (event) {
            event.preventDefault();
            if (camposAluno.disabled) return;

            const nomeDigitado = document.getElementById("registerName").value;
            const emailDigitado = document.getElementById("registerEmail").value;
            const senhaDigitada = document.getElementById("registerPassword").value;
            const confirmaSenha = document.getElementById("registerConfirmPassword").value;

            if (senhaDigitada !== confirmaSenha) {
                alert("As senhas não batem! Digite senhas iguais.");
                return;
            }

            const usuario = {
                nome: nomeDigitado,
                email: emailDigitado,
                senha: senhaDigitada
            };

            try {
                const resposta = await fetch(`${API_BASE_URL}/cadastro`, {
    credentials: 'include',
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(usuario)
                });

                const resultado = await resposta.json();

                if (resposta.ok) {
                    alert("Sucesso! " + resultado.mensagem + "\nAgora faça seu login.");
                    registerForm.reset();
                    window.location.href = "login.html";
                } else {
                    alert("Erro do Servidor: " + resultado.erro);
                }

            } catch (erro) {
                alert("Erro de conexão! Verifique se o servidor está disponível.");
                console.error(erro);
            }
        });
    }
});
