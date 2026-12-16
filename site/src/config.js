import { VERSAO } from './versao'

const RELEASES = 'https://github.com/marcelin1555/SIGBEF/releases'

// Link direto pro pacote do sistema de quem visita; celular e o resto vão pras releases.
function pacote(ua) {
  const base = `${RELEASES}/download/v${VERSAO}/`
  if (/Android|iPhone|iPad|Mobile/i.test(ua)) return RELEASES
  if (/Windows/.test(ua)) return `${base}SIGBEF_Setup_v${VERSAO}.exe`
  if (/Macintosh/.test(ua)) return `${base}SIGBEF-${VERSAO}-macos.zip`
  if (/Linux/.test(ua)) return `${base}SIGBEF-${VERSAO}-linux-x64.tar.gz`
  return RELEASES
}

// Endereços usados em todo o site. Mude aqui e todos os botões e links acompanham.
export const LINKS = {
  download: pacote(navigator.userAgent),
  releases: RELEASES,
  repositorio: 'https://github.com/marcelin1555/SIGBEF',
  problemas: 'https://github.com/marcelin1555/SIGBEF/issues',
  whatsapp: 'https://wa.me/5584991424110',
}
