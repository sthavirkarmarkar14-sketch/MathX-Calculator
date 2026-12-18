from flask import Flask, request, jsonify, render_template_string
import sympy as sp

app = Flask(__name__)
x = sp.symbols('x')

# --- THE FRONTEND: Modern Full-Page Layout ---
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MathX - Advanced Web Calculator</title>
    <style>
        :root {
            --bg-base: #0b1120;
            --calc-bg: rgba(30, 41, 59, 0.4);
            --panel-bg: rgba(15, 23, 42, 0.6);
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --btn-bg: rgba(51, 65, 85, 0.5);
            --btn-hover: rgba(71, 85, 105, 0.9);
            --accent: #3b82f6;
            --accent-hover: #2563eb;
            --danger: #ef4444;
            --glow: #3b82f640;
        }
        
        body {
            background-color: var(--bg-base);
            color: var(--text-main);
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            margin: 0;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
            position: relative;
        }

        /* Abstract Background Glows */
        .blob-1 { position: absolute; top: -10%; left: -10%; width: 500px; height: 500px; background: rgba(59, 130, 246, 0.2); border-radius: 50%; filter: blur(100px); z-index: -1; }
        .blob-2 { position: absolute; bottom: -10%; right: -10%; width: 600px; height: 600px; background: rgba(139, 92, 246, 0.15); border-radius: 50%; filter: blur(120px); z-index: -1; }

        /* Navigation Bar */
        nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1.5rem 4rem;
            background: rgba(11, 17, 32, 0.8);
            backdrop-filter: blur(12px);
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }
        .logo { font-size: 1.5rem; font-weight: bold; letter-spacing: 1px; display: flex; align-items: center; gap: 10px;}
        .logo span { color: var(--accent); }
        
        /* Main Layout */
        main {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 4rem;
            padding: 2rem 4rem;
            max-width: 1400px;
            margin: 0 auto;
            width: 100%;
            box-sizing: border-box;
        }

        /* Left Side: Info Panel */
        .info-panel {
            flex: 1;
            max-width: 500px;
        }
        .badge { background: rgba(59, 130, 246, 0.1); color: var(--accent); padding: 6px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; margin-bottom: 1rem; display: inline-block;}
        h1 { font-size: 3.5rem; margin: 0 0 1rem 0; line-height: 1.1; }
        p.subtitle { color: var(--text-muted); font-size: 1.2rem; line-height: 1.6; margin-bottom: 2rem; }
        
        .feature-card {
            background: var(--panel-bg);
            border: 1px solid rgba(255,255,255,0.05);
            padding: 1.5rem;
            border-radius: 16px;
            margin-bottom: 1rem;
            backdrop-filter: blur(8px);
        }
        .feature-card h3 { margin: 0 0 0.5rem 0; color: #fff; }
        .feature-card p { margin: 0; color: var(--text-muted); font-size: 0.95rem; line-height: 1.5;}

        /* Right Side: Calculator */
        .calculator {
            background: var(--calc-bg);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            padding: 2.5rem;
            border-radius: 24px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255,255,255,0.1);
            border: 1px solid rgba(255, 255, 255, 0.08);
            width: 360px;
        }
        
        /* Calculator Screen */
        .display-container {
            background: rgba(11, 17, 32, 0.7);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: inset 0 4px 6px rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.02);
        }
        .display {
            width: 100%;
            background: transparent;
            border: none;
            font-size: 2.5rem;
            color: white;
            text-align: right;
            box-sizing: border-box;
            outline: none;
            font-family: inherit;
        }
        
        /* Calculator Grid */
        .grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
        }
        button {
            background: var(--btn-bg);
            color: var(--text-main);
            border: 1px solid rgba(255, 255, 255, 0.03);
            padding: 18px 10px;
            font-size: 1.25rem;
            border-radius: 14px;
            cursor: pointer;
            transition: all 0.2s ease;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        button:hover { background: var(--btn-hover); transform: translateY(-2px); }
        button:active { transform: translateY(0); }
        
        .accent { background: var(--accent); font-weight: bold; }
        .accent:hover { background: var(--accent-hover); box-shadow: 0 0 15px var(--glow); }
        .clear { background: var(--danger); }
        .clear:hover { background: #dc2626; box-shadow: 0 0 15px rgba(239, 68, 68, 0.4); }

        /* Footer */
        footer {
            text-align: center;
            padding: 2rem;
            color: var(--text-muted);
            border-top: 1px solid rgba(255,255,255,0.05);
            font-size: 0.9rem;
        }
    </style>
</head>
<body>

    <!-- Background Orbs -->
    <div class="blob-1"></div>
    <div class="blob-2"></div>

    <!-- Top Navigation -->
    <nav>
        <div class="logo">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#3b82f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2" ry="2"></rect><line x1="8" y1="6" x2="16" y2="6"></line><line x1="16" y1="14" x2="16" y2="14.01"></line><line x1="12" y1="14" x2="12" y2="14.01"></line><line x1="8" y1="14" x2="8" y2="14.01"></line><line x1="16" y1="18" x2="16" y2="18.01"></line><line x1="12" y1="18" x2="12" y2="18.01"></line><line x1="8" y1="18" x2="8" y2="18.01"></line></svg>
            Math<span>X</span>
        </div>
        <div style="color: var(--text-muted); font-size: 0.9rem;">Python + Flask + Sympy</div>
    </nav>

    <!-- Main Content -->
    <main>
        <!-- Left Side: Information -->
        <section class="info-panel">
            <div class="badge">Version 2.0 Live</div>
            <h1>Next-Gen<br>Web Calculus.</h1>
            <p class="subtitle">Compute standard arithmetic, instantly solve symbolic derivatives, and find indefinite integrals directly in your browser.</p>
            
            <div class="feature-card">
                <h3>📈 Differentiation (diff)</h3>
                <p>Type an equation like <code>x**2 + 3*x</code> and click <strong>diff</strong> to instantly find the slope equation.</p>
            </div>
            
            <div class="feature-card">
                <h3>📉 Integration (intg)</h3>
                <p>Type an equation like <code>2*x</code> and click <strong>intg</strong> to calculate the area under the curve.</p>
            </div>
        </section>

        <!-- Right Side: The Calculator -->
        <section class="calculator">
            <div class="display-container">
                <input type="text" id="display" class="display" placeholder="0" autocomplete="off">
            </div>
            <div class="grid">
                <button onclick="append('(')">(</button>
                <button onclick="append(')')">)</button>
                <button onclick="append('x')">x</button>
                <button class="clear" onclick="clearDisplay()">C</button>
                
                <button onclick="append('7')">7</button>
                <button onclick="append('8')">8</button>
                <button onclick="append('9')">9</button>
                <button onclick="append('+')" class="accent">+</button>
                
                <button onclick="append('4')">4</button>
                <button onclick="append('5')">5</button>
                <button onclick="append('6')">6</button>
                <button onclick="append('-')" class="accent">-</button>
                
                <button onclick="append('1')">1</button>
                <button onclick="append('2')">2</button>
                <button onclick="append('3')">3</button>
                <button onclick="append('*')" class="accent">×</button>
                
                <button onclick="append('0')">0</button>
                <button onclick="append('.')">.</button>
                <button onclick="append('**')">^</button>
                <button onclick="append('/')" class="accent">÷</button>

                <button onclick="calculate('eval')" class="accent" style="grid-column: span 2;">=</button>
                <button onclick="calculate('diff')" class="accent">diff</button>
                <button onclick="calculate('intg')" class="accent">intg</button>
            </div>
        </section>
    </main>

    <!-- Footer -->
    <footer>
        <p>Built with Python Flask & Sympy.</p>
    </footer>

    <!-- JavaScript Engine -->
    <script>
        const display = document.getElementById('display');

        function append(value) {
            if (display.value === 'Error') display.value = '';
            display.value += value;
        }

        function clearDisplay() {
            display.value = '';
        }

        async function calculate(actionType) {
            const expression = display.value;
            if (!expression) return;
            
            display.style.opacity = '0.5'; // Visual feedback while loading
            
            try {
                const response = await fetch('/solve', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ expr: expression, action: actionType })
                });
                
                const data = await response.json();
                display.value = data.result;
            } catch (error) {
                display.value = "Error";
            } finally {
                display.style.opacity = '1';
            }
        }

        // Allow typing with physical keyboard
        document.addEventListener('keydown', (event) => {
            if (event.key === 'Enter') {
                calculate('eval');
            }
        });
    </script>
</body>
</html>
"""

# --- THE BACKEND ---
@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

@app.route('/solve', methods=['POST'])
def solve():
    data = request.json
    expr = data.get('expr', '')
    action = data.get('action', 'eval')
    
    try:
        equation = sp.sympify(expr)
        if action == 'eval':
            result = str(equation.evalf())
        elif action == 'diff':
            result = str(sp.diff(equation, x))
        elif action == 'intg':
            result = str(sp.integrate(equation, x))
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"result": "Error"})

if __name__ == '__main__':
    print("\n🚀 Modern MathX Website is running! Open your browser and visit: http://127.0.0.1:5000\n")
    app.run(debug=True)
