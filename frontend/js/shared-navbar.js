function getActiveSection() {
  const page = (window.location.pathname.split('/').pop() || '').toLowerCase();

  if (page === 'turma-aluno.html') return 'Turmas';
  if (page === 'perfil.html') return 'Perfil';
  if (page === 'trilhas.html' || page === 'home.html' || page === '') return 'Trilhas';
  return 'Trilhas';
}

function buildSharedNavbar(activeSection) {
  const isTrilhas = activeSection === 'Trilhas';
  const isTurmas = activeSection === 'Turmas';
  const isPerfil = activeSection === 'Perfil';

  return `
<nav class="bottom-nav" aria-label="Navegação principal">
  <div class="sidebar-logo">
    <a href="index.html" aria-label="Ir para a página inicial" class="sidebar-logo-link">
      <img src="/assets/brand/mentis.svg" alt="Mentis By Sementis" class="marca-mentis">
    </a>
  </div>
  <div class="nav-items-wrapper">
    <a class="nav-item ${isTrilhas ? 'active' : ''}" href="home.html" ${isTrilhas ? 'aria-current="page"' : ''}>
      <img src="assets/icons/menu_rodape_tarefa.png" alt="">
      <span>Trilhas</span>
    </a>
    <a class="nav-item ${isTurmas ? 'active' : ''}" href="turma-aluno.html" ${isTurmas ? 'aria-current="page"' : ''}>
      <img src="assets/icons/turma_icon.png" alt="">
      <span>Turmas</span>
    </a>
    <a class="nav-item ${isPerfil ? 'active' : ''}" href="perfil.html" ${isPerfil ? 'aria-current="page"' : ''}>
      <img src="assets/icons/menu_rodape_usuario.png" alt="">
      <span>Perfil</span>
    </a>
  </div>
</nav>
  `;
}

function mountSharedNavbar() {
  const host = document.getElementById('shared-navbar-root');
  if (!host || host.dataset.mounted === 'true') return;

  const activeSection = getActiveSection();
  host.innerHTML = buildSharedNavbar(activeSection);
  host.dataset.mounted = 'true';

  // Links normais preservam Ctrl/Cmd+clique, histórico e transições nativas.
  host.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]');
    if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (link.href === window.location.href) event.preventDefault();
  });

  // Pré-carregamento suave (instant prefetch) das páginas nos links da navbar
  const links = host.querySelectorAll('a[href$=".html"]');
  const prefetched = new Set();
  links.forEach(link => {
    const url = link.getAttribute('href');
    if (!url || url.startsWith('http') || url === '#' || prefetched.has(url)) return;

    const prefetch = () => {
      if (prefetched.has(url)) return;
      prefetched.add(url);
      const prefetchLink = document.createElement('link');
      prefetchLink.rel = 'prefetch';
      prefetchLink.href = url;
      prefetchLink.as = 'document';
      document.head.appendChild(prefetchLink);
    };

    link.addEventListener('mouseenter', prefetch, { passive: true });
    link.addEventListener('touchstart', prefetch, { passive: true });
  });
}

// Monta imediatamente se o container já existir no DOM, ou aguarda se estiver no head
if (document.getElementById('shared-navbar-root')) {
  mountSharedNavbar();
} else if (document.readyState !== 'loading') {
  mountSharedNavbar();
} else {
  document.addEventListener('DOMContentLoaded', mountSharedNavbar);
}


