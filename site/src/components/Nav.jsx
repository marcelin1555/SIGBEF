import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'
import { LINKS } from '../config'

const links = [
  { to: '/escolas', label: 'Para escolas' },
  { to: '/funcionalidades', label: 'Funcionalidades' },
  { to: '/download', label: 'Como instalar' },
  { to: '/planos', label: 'Planos' },
  { to: '/equipe', label: 'Equipe' },
  { to: '/eventos', label: 'Eventos' },
  { to: '/novidades', label: 'Novidades' },
]

export default function Nav() {
  const [open, setOpen] = useState(false)

  return (
    <nav className="sticky top-0 z-50 bg-white border-b border-gray-200 shadow-sm">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 flex items-center justify-between h-16">
        <Link to="/" className="flex items-center gap-2" onClick={() => setOpen(false)}>
          <img src="/logo-64.png" alt="SIGBEF" width="32" height="32" className="h-8 w-8 rounded" />
          <span className="font-titulo font-extrabold text-xl text-dark">SIGBEF</span>
        </Link>

        <div className="hidden lg:flex items-center gap-5 whitespace-nowrap text-sm font-medium">
          {links.map(({ to, label }) => (
            <NavLink key={to} to={to}
              className={({ isActive }) =>
                isActive
                  ? 'text-primary font-semibold'
                  : 'text-gray-600 hover:text-primary transition-colors'
              }>
              {label}
            </NavLink>
          ))}
          <a href={LINKS.download} target="_blank" rel="noopener noreferrer"
            className="bg-primary text-white px-4 py-2 rounded-lg hover:bg-dark transition-colors">
            Baixar agora
          </a>
        </div>

        <button type="button" className="lg:hidden p-2.5 -mr-2.5 rounded-lg text-gray-600 hover:bg-gray-50"
          onClick={() => setOpen(o => !o)} aria-label="Menu" aria-expanded={open}>
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            {open
              ? <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              : <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />}
          </svg>
        </button>
      </div>

      {/* inert quando fechado: sem isso, os links continuam focáveis por
          teclado/leitor de tela mesmo com o menu visualmente recolhido
          (max-h-0), porque overflow-hidden só corta a exibição. */}
      <div className={`lg:hidden overflow-hidden transition-all duration-300 ease-in-out ${open ? 'max-h-[32rem]' : 'max-h-0'}`}
        inert={!open}>
        <div className="border-t border-gray-100 bg-white px-4 py-3 flex flex-col gap-1">
          {links.map(({ to, label }) => (
            <NavLink key={to} to={to} onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `px-2 py-2.5 rounded-lg text-sm font-medium ${isActive ? 'bg-blue-50 text-primary font-semibold' : 'text-gray-700 hover:bg-gray-50'}`
              }>
              {label}
            </NavLink>
          ))}
          <a href={LINKS.download} target="_blank" rel="noopener noreferrer"
            className="mt-2 bg-primary text-white px-4 py-2.5 rounded-lg text-center text-sm font-bold">
            Baixar agora
          </a>
        </div>
      </div>
    </nav>
  )
}
