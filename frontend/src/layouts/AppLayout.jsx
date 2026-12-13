import Navbar from '../components/Navbar.jsx';

export default function AppLayout({ children }) {
  return <div className="app-shell"><Navbar /><main id="main-content" className="app-content">{children}</main><footer className="app-footer"><span>© {new Date().getFullYear()} EventHub</span><span>Discover. Book. Experience.</span></footer></div>;
}
