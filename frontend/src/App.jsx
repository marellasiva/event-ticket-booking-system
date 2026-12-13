const highlights = [
  { number: '01', title: 'Find your next moment', detail: 'Browse live music, arts, food, and more.' },
  { number: '02', title: 'Book with confidence', detail: 'Clear details and a smooth booking flow.' },
  { number: '03', title: 'Keep every ticket close', detail: 'Your plans and bookings, together in one place.' },
];

export default function App() {
  return (
    <main className="min-h-screen overflow-hidden bg-[#f7f7fb] text-slate-900">
      <nav className="flex items-center justify-between bg-[#10162f] px-6 py-5 text-white sm:px-10 lg:px-16">
        <a className="flex items-center gap-2 text-xl font-bold tracking-tight" href="/" aria-label="EventHub home">
          <span className="grid size-8 place-items-center rounded-lg bg-violet-500 text-sm">E</span>
          Event<span className="text-violet-300">Hub</span>
        </a>
        <span className="rounded-full border border-white/15 px-4 py-2 text-xs font-medium text-slate-300">Apprenticeship project · Phase 1</span>
      </nav>

      <section className="relative mx-auto max-w-7xl px-6 pb-20 pt-20 sm:px-10 sm:pt-28 lg:px-16">
        <div className="pointer-events-none absolute -right-36 -top-32 size-[28rem] rounded-full bg-violet-300/30 blur-3xl" />
        <div className="relative max-w-3xl">
          <p className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-200 bg-white/80 px-4 py-2 text-sm font-medium text-violet-800 shadow-sm">
            <span className="size-2 rounded-full bg-violet-500" /> Your next great story starts here
          </p>
          <h1 className="text-5xl font-semibold leading-[1.08] tracking-tight sm:text-6xl lg:text-7xl">
            Make room for <span className="bg-gradient-to-r from-indigo-600 to-violet-500 bg-clip-text text-transparent">what moves you.</span>
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-slate-600">
            Discover experiences worth showing up for. EventHub is getting ready to make finding and booking your next event feel effortless.
          </p>
          <div className="mt-9 flex flex-wrap items-center gap-4">
            <span className="rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20">Coming soon</span>
            <a className="text-sm font-semibold text-slate-600 transition hover:text-indigo-700" href="https://fastapi.tiangolo.com/" target="_blank" rel="noreferrer">API docs ↗</a>
          </div>
        </div>

        <div className="relative mt-20 grid gap-4 md:grid-cols-3">
          {highlights.map((item) => (
            <article key={item.number} className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm shadow-slate-900/[0.03]">
              <span className="text-xs font-bold tracking-[0.18em] text-violet-600">{item.number}</span>
              <h2 className="mt-5 text-lg font-semibold tracking-tight">{item.title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-500">{item.detail}</p>
            </article>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-200/80 px-6 py-6 text-center text-xs text-slate-500 sm:px-10 lg:px-16">
        EventHub · A work in progress, built one thoughtful step at a time.
      </footer>
    </main>
  );
}
