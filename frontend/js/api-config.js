// Interface e API compartilham a mesma origem na implantação do Mentis.
const { hostname, port } = window.location;
const API_BASE_URL = (hostname === 'localhost' || hostname === '127.0.0.1') && port === '3000'
    ? 'http://127.0.0.1:5000'
    : window.location.origin;
