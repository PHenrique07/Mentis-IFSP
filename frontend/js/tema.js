(() => {
    const chaveTema = 'mentis-tema';
    const sistemaEscuro = window.matchMedia('(prefers-color-scheme: dark)');
    let tema = 'sistema';

    try {
        const salvo = localStorage.getItem(chaveTema);
        if (salvo === 'claro' || salvo === 'escuro') tema = salvo;
    } catch {
        // Em modo restrito, a seleção vale durante esta página.
    }

    function aplicarTema() {
        if (tema === 'sistema') {
            delete document.documentElement.dataset.tema;
        } else {
            document.documentElement.dataset.tema = tema;
        }

        const corNavegador = document.querySelector('meta[name="theme-color"]');
        if (corNavegador) {
            corNavegador.content = getComputedStyle(document.body).backgroundColor;
        }
    }

    function trocarTema() {
        const raiz = document.documentElement;
        raiz.classList.add('trocando-tema');
        aplicarTema();
        requestAnimationFrame(() => {
            requestAnimationFrame(() => raiz.classList.remove('trocando-tema'));
        });
    }

    if (tema !== 'sistema') document.documentElement.dataset.tema = tema;
    sistemaEscuro.addEventListener('change', () => {
        if (tema === 'sistema') trocarTema();
    });

    document.addEventListener('DOMContentLoaded', () => {
        aplicarTema();
        const rotulo = document.createElement('label');
        rotulo.className = 'controle-tema';
        rotulo.textContent = 'Aparência';
        const seletor = document.createElement('select');
        seletor.append(
            new Option('Do dispositivo', 'sistema'),
            new Option('Claro', 'claro'),
            new Option('Escuro', 'escuro')
        );
        seletor.value = tema;
        seletor.addEventListener('change', () => {
            tema = seletor.value;
            trocarTema();
            try {
                localStorage.setItem(chaveTema, tema);
            } catch {
                // A preferência já foi aplicada nesta página.
            }
        });
        rotulo.append(seletor);

        const destino = document.querySelector('[data-controle-tema]');
        if (destino) {
            destino.append(rotulo);
        } else {
            const rodape = document.createElement('div');
            rodape.className = 'rodape-tema';
            rodape.append(rotulo);
            document.body.append(rodape);
        }
    });
})();
