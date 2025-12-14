/**
 * Asterisk Billing System - Info Page
 * Flask Backend Setup Guide
 */

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
            🔐 Asterisk Billing System
          </h1>
          <p className="text-xl text-gray-300">
            Flask Backend with Google OAuth 2.0
          </p>
        </div>

        {/* Quick Start Box */}
        <div className="bg-gradient-to-r from-green-500/20 to-emerald-500/20 rounded-3xl p-8 border border-green-400/40 shadow-2xl mb-8">
          <h2 className="text-3xl font-bold mb-6 text-center">⚡ ЯАРАЛТАЙ ЭХЛҮҮЛЭХ</h2>
          
          <div className="grid md:grid-cols-2 gap-6">
            {/* Windows */}
            <div className="bg-black/30 rounded-2xl p-6 border border-white/10">
              <div className="text-2xl font-bold mb-4 flex items-center gap-2">
                <span>🪟</span>
                <span>Windows</span>
              </div>
              <div className="space-y-3 font-mono text-sm">
                <div className="bg-black/40 rounded-lg p-3">
                  <div className="text-green-400 mb-1"># 1. Migration (нэг удаа)</div>
                  <div className="text-white">RUN_MIGRATION.bat</div>
                </div>
                <div className="bg-black/40 rounded-lg p-3">
                  <div className="text-blue-400 mb-1"># 2. Server эхлүүлэх</div>
                  <div className="text-white">START_SERVER.bat</div>
                </div>
              </div>
            </div>

            {/* Mac/Linux */}
            <div className="bg-black/30 rounded-2xl p-6 border border-white/10">
              <div className="text-2xl font-bold mb-4 flex items-center gap-2">
                <span>🐧</span>
                <span>Mac / Linux</span>
              </div>
              <div className="space-y-3 font-mono text-sm">
                <div className="bg-black/40 rounded-lg p-3">
                  <div className="text-purple-400 mb-1"># 0. Permissions (нэг удаа)</div>
                  <div className="text-white">chmod +x *.sh</div>
                </div>
                <div className="bg-black/40 rounded-lg p-3">
                  <div className="text-green-400 mb-1"># 1. Migration</div>
                  <div className="text-white">./RUN_MIGRATION.sh</div>
                </div>
                <div className="bg-black/40 rounded-lg p-3">
                  <div className="text-blue-400 mb-1"># 2. Server</div>
                  <div className="text-white">./START_SERVER.sh</div>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6 text-center">
            <div className="text-gray-300 mb-2">Дараа нь browser дээр нээнэ үү:</div>
            <a 
              href="http://localhost:5000/login" 
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block text-2xl font-bold text-white bg-gradient-to-r from-purple-500 to-pink-500 px-8 py-3 rounded-xl hover:scale-105 transition-transform"
            >
              http://localhost:5000/login
            </a>
          </div>
        </div>

        {/* Main Content */}
        <div className="bg-white/10 backdrop-blur-lg rounded-3xl p-8 border border-white/20 shadow-2xl">
          <div className="space-y-6">
            {/* Status */}
            <div className="flex items-center gap-3 pb-6 border-b border-white/20">
              <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
              <span className="text-lg">Flask Backend амжилттай бүтээгдлээ!</span>
            </div>

            {/* Scripts тайлбар */}
            <div>
              <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
                <span>📜</span>
                <span>Автомат Scripts</span>
              </h2>
              
              <div className="grid gap-4">
                <div className="bg-gradient-to-r from-green-500/10 to-green-600/10 rounded-xl p-4 border border-green-400/30">
                  <div className="font-bold text-green-300 mb-2">🔧 RUN_MIGRATION (.bat / .sh)</div>
                  <ul className="text-sm text-gray-200 space-y-1 ml-4">
                    <li>✓ MySQL холболт шалгана</li>
                    <li>✓ OAuth талбарууд (oauth_provider, oauth_id, avatar_url) нэмнэ</li>
                    <li>✓ Аль хэдийн байвал алгасна - дахин ажиллуулж болно</li>
                    <li>✓ Талбаруудын мэдээлэл харуулна</li>
                  </ul>
                </div>

                <div className="bg-gradient-to-r from-blue-500/10 to-blue-600/10 rounded-xl p-4 border border-blue-400/30">
                  <div className="font-bold text-blue-300 mb-2">🚀 START_SERVER (.bat / .sh)</div>
                  <ul className="text-sm text-gray-200 space-y-1 ml-4">
                    <li>✓ Virtual environment автоматаар үүсгэнэ</li>
                    <li>✓ Dependencies автоматаар суулгана (requirements.txt)</li>
                    <li>✓ Flask server эхлүүлнэ (port 5000)</li>
                    <li>✓ Browser холбоос харуулна</li>
                  </ul>
                </div>
              </div>
            </div>

            {/* Features */}
            <div className="pt-6 border-t border-white/20">
              <h3 className="text-xl font-bold mb-4">✅ Features</h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-green-400 font-semibold">🔐 Google OAuth 2.0</div>
                  <div className="text-sm text-gray-300">One-click sign in + 5000₮ bonus</div>
                </div>
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-blue-400 font-semibold">🔒 Bcrypt Password</div>
                  <div className="text-sm text-gray-300">Secure password hashing</div>
                </div>
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-purple-400 font-semibold">💾 MySQL Database</div>
                  <div className="text-sm text-gray-300">SQLAlchemy ORM</div>
                </div>
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-pink-400 font-semibold">📱 Glassmorphism UI</div>
                  <div className="text-sm text-gray-300">Dark mode design</div>
                </div>
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-yellow-400 font-semibold">🎭 Dynamic UI</div>
                  <div className="text-sm text-gray-300">PREPAID / POSTPAID auto-detect</div>
                </div>
                <div className="bg-black/20 rounded-lg p-3">
                  <div className="text-indigo-400 font-semibold">📊 Call/SMS Tracking</div>
                  <div className="text-sm text-gray-300">Full history + billing</div>
                </div>
              </div>
            </div>

            {/* Database Info */}
            <div className="pt-6 border-t border-white/20">
              <h3 className="text-xl font-bold mb-4">🗄️ Database</h3>
              <div className="bg-black/30 rounded-lg p-4 space-y-2 text-sm font-mono">
                <div><span className="text-gray-400">Host:</span> <span className="text-green-300">localhost</span></div>
                <div><span className="text-gray-400">User:</span> <span className="text-green-300">root</span></div>
                <div><span className="text-gray-400">Password:</span> <span className="text-green-300">1234</span></div>
                <div><span className="text-gray-400">Database:</span> <span className="text-green-300">billing_db</span></div>
              </div>
            </div>

            {/* Demo Account */}
            <div className="pt-6 border-t border-white/20">
              <h3 className="text-xl font-bold mb-4">👤 Demo хэрэглэгч</h3>
              <div className="bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-lg p-4 border border-purple-400/30">
                <div className="space-y-2 font-mono text-sm">
                  <div><span className="text-gray-300">Утасны дугаар:</span> <span className="text-purple-300">99887766</span></div>
                  <div><span className="text-gray-300">Нууц үг:</span> <span className="text-purple-300">password123</span></div>
                  <div className="text-yellow-300 text-xs mt-2">✨ Google OAuth-ээр шинэ хэрэглэгч үүсгэвэл 5000₮ welcome bonus авна!</div>
                </div>
              </div>
            </div>

            {/* Documentation Links */}
            <div className="pt-6 border-t border-white/20">
              <h3 className="text-xl font-bold mb-4">📚 Documentation</h3>
              <div className="grid gap-3">
                <div className="bg-gradient-to-r from-green-500/10 to-green-600/10 rounded-lg p-3 border border-green-400/30">
                  <div className="font-semibold text-green-300">📖 README_START.md</div>
                  <div className="text-sm text-gray-300">⚡ 3 алхамд эхлүүлэх заавар</div>
                </div>
                <div className="bg-gradient-to-r from-blue-500/10 to-blue-600/10 rounded-lg p-3 border border-blue-400/30">
                  <div className="font-semibold text-blue-300">📖 START_GUIDE.md</div>
                  <div className="text-sm text-gray-300">🚀 Дэлгэрэнгүй 5 алхамт заавар</div>
                </div>
                <div className="bg-gradient-to-r from-purple-500/10 to-purple-600/10 rounded-lg p-3 border border-purple-400/30">
                  <div className="font-semibold text-purple-300">📖 GOOGLE_OAUTH_GUIDE.md</div>
                  <div className="text-sm text-gray-300">🔐 Google OAuth 2.0 setup</div>
                </div>
                <div className="bg-gradient-to-r from-pink-500/10 to-pink-600/10 rounded-lg p-3 border border-pink-400/30">
                  <div className="font-semibold text-pink-300">📖 DATABASE_GUIDE.md</div>
                  <div className="text-sm text-gray-300">💾 MySQL database тохиргоо</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 space-y-2">
          <p className="text-gray-400 text-sm">
            Бүх файлууд <span className="text-purple-400 font-mono">/flask_app</span> folder дотор байна
          </p>
          <p className="text-gray-500 text-xs">
            Тусламж хэрэгтэй бол: <span className="font-mono text-gray-400">python check_system.py</span>
          </p>
        </div>
      </div>
    </div>
  );
}