import { Ghost, Shield, Zap, Database, Code } from 'lucide-react';

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-xl border border-qc-border bg-qc-card p-5 flex flex-col gap-3">
      <h3 className="text-sm font-semibold text-qc-text">{title}</h3>
      <div className="text-sm text-qc-muted leading-relaxed">{children}</div>
    </div>
  );
}

function Badge({ label }: { label: string }) {
  return (
    <span className="inline-block px-2 py-0.5 rounded-md bg-qc-elevated border border-qc-border text-xs font-mono text-qc-muted mr-1 mb-1">
      {label}
    </span>
  );
}

export function AboutPage() {
  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-5 py-6 px-4">
      {/* Hero */}
      <div className="flex items-center gap-4 py-4">
        <div className="p-3 rounded-xl bg-qc-elevated border border-qc-border">
          <Ghost size={28} className="text-qc-orange" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-qc-text">QueryCraft</h2>
          <p className="text-sm text-qc-muted">Speak to your database. Get the query.</p>
        </div>
      </div>

      <Section title="What is QueryCraft?">
        <p>
          QueryCraft converts natural-language English questions into validated, executable SQLite
          queries. It is designed for people who want to explore relational databases without
          writing SQL themselves.
        </p>
      </Section>

      <Section title="How it works">
        <ol className="flex flex-col gap-2 list-decimal list-inside">
          <li>Select a sample database (University or Company).</li>
          <li>Type your question in plain English, or click an example.</li>
          <li>The backend sends your question and the database schema to Google Gemini AI.</li>
          <li>Gemini returns a SQL SELECT query and a plain-English explanation.</li>
          <li>The query passes through a SQLGlot validation pipeline before it is shown to you.</li>
          <li>You can review and edit the SQL in the built-in editor.</li>
          <li>Click Run Query to execute it against the read-only SQLite database.</li>
          <li>Results appear in a table. Export them as CSV if you need them.</li>
        </ol>
      </Section>

      <Section title="AI Mode vs Demo Mode">
        <p>
          When a Gemini API key is configured in the backend, QueryCraft uses <strong className="text-qc-text">AI Mode</strong>.
          Gemini translates arbitrary English questions into SQL using your actual database schema.
        </p>
        <p className="mt-2">
          Without an API key, QueryCraft runs in <strong className="text-qc-text">Demo Mode</strong>.
          A limited set of rule-based templates handles a small selection of common questions.
          The mode indicator in the sidebar and on each generated query makes this clear.
        </p>
      </Section>

      <Section title="Security model">
        <div className="flex items-start gap-3">
          <Shield size={16} className="text-qc-orange mt-0.5 flex-shrink-0" />
          <div>
            <p className="font-medium text-qc-text mb-1">Your data is protected by multiple layers:</p>
            <ul className="flex flex-col gap-1 text-xs">
              <li>• All generated SQL is validated by SQLGlot before execution.</li>
              <li>• Only SELECT queries are permitted. INSERT, UPDATE, DELETE, DROP, and PRAGMA are blocked.</li>
              <li>• SQLite connections are opened in read-only URI mode.</li>
              <li>• An SQLite authorizer callback denies any write or schema-change operation.</li>
              <li>• Only the two provided sample databases can be queried. No path traversal is possible.</li>
              <li>• Your Gemini API key is never sent to the frontend or logged.</li>
              <li>• Results are capped at 100 rows. Queries time out after 5 seconds.</li>
            </ul>
          </div>
        </div>
      </Section>

      <Section title="Technology stack">
        <div className="flex flex-col gap-3">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <Code size={12} className="text-qc-purple" />
              <span className="text-xs font-medium text-qc-text">Frontend</span>
            </div>
            <div>
              {['React 19', 'TypeScript', 'Vite', 'Tailwind CSS', 'TanStack Query', 'React Router', 'Monaco Editor', 'Lucide React'].map(t => <Badge key={t} label={t} />)}
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <Database size={12} className="text-qc-orange" />
              <span className="text-xs font-medium text-qc-text">Backend</span>
            </div>
            <div>
              {['Python 3.11+', 'FastAPI', 'SQLAlchemy', 'SQLGlot', 'Pydantic v2', 'google-genai'].map(t => <Badge key={t} label={t} />)}
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <Zap size={12} className="text-qc-orange" />
              <span className="text-xs font-medium text-qc-text">AI</span>
            </div>
            <div>
              {['Google Gemini 2.0 Flash', 'Structured JSON output', 'Schema-grounded generation'].map(t => <Badge key={t} label={t} />)}
            </div>
          </div>
        </div>
      </Section>

      <Section title="Known limitations">
        <ul className="flex flex-col gap-1 text-xs">
          <li>• Only the two provided sample databases are available. You cannot connect your own database in this MVP.</li>
          <li>• Demo Mode supports only a limited set of questions. Configure a Gemini API key for full natural-language support.</li>
          <li>• Query results are capped at 100 rows.</li>
          <li>• History is stored in localStorage and is lost when the browser storage is cleared.</li>
          <li>• The application does not support authentication or multi-user sessions.</li>
        </ul>
      </Section>
    </div>
  );
}
