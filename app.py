import json, os, re, secrets, unicodedata
from datetime import datetime, timezone, timedelta
from flask import Flask, request, abort, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DATA = "datos.json"
META = datetime(2027, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=-7)))

def cargar():
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    return {"personas": {}}

def guardar(d):
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def slug(nombre):
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "amigo"

CSS = """
<style>
body{margin:0;font-family:Arial,sans-serif;background:#0b1026;color:#fff;text-align:center;padding:30px 18px}
.caja{max-width:560px;margin:auto;background:#171d3d;padding:28px;border-radius:20px}
input,textarea{width:100%;box-sizing:border-box;padding:14px;margin:8px 0;border:0;border-radius:12px;font-size:16px}
button{width:100%;padding:15px;border:0;border-radius:12px;background:#f5c542;font-size:17px;font-weight:bold;cursor:pointer}
a{color:#f5c542;word-break:break-all}
.regalo{background:#232a52;padding:16px;border-radius:14px;margin:12px 0;text-align:left}
#cuenta{font-size:28px;font-weight:bold;color:#f5c542}
</style>
<script>
function tick(){
  let falta = new Date("2027-01-01T00:00:00-07:00") - new Date();
  let el = document.getElementById("cuenta");
  if(!el) return;
  if(falta <= 0){ el.textContent = "¡Feliz Año Nuevo! 🎉"; return; }
  let s = Math.floor(falta/1000);
  el.textContent = Math.floor(s/86400)+" días · "+Math.floor(s%86400/3600)+" h · "+Math.floor(s%3600/60)+" min · "+(s%60)+" s";
}
setInterval(tick,1000); window.onload=tick;
</script>
"""

@app.route("/")
def inicio():
    return render_template_string(CSS + """
    <div class="caja">
      <h1>🥂 Buenos deseos secretos</h1>
      <p id="cuenta"></p>
      <p>Crea tu link personal y compártelo para que te dejen regalos.</p>
      <form method="post" action="/crear">
        <input name="nombre" placeholder="Tu nombre" maxlength="40" required>
        <input name="contra" type="password" placeholder="Crea una contraseña" minlength="4" required>
        <button>Crear mi link 🎁</button>
      </form>
      <p>Guarda bien tu contraseña, con esa abres tus regalos.</p>
    </div>
    """)

@app.route("/crear", methods=["POST"])
def crear():
    nombre = request.form["nombre"].strip()
    d = cargar()
    pid = slug(nombre) + "-" + secrets.token_hex(2)
    d["personas"][pid] = {
        "nombre": nombre,
        "contra": generate_password_hash(request.form["contra"]),
        "deseos": [],
    }
    guardar(d)
    base = request.host_url.rstrip("/")
    return render_template_string(CSS + """
    <div class="caja">
      <h1>¡Listo, {{nombre}}! 🎁</h1>
      <p><b>Comparte este link para que te dejen regalos:</b></p>
      <p><a href="{{base}}/para/{{pid}}">{{base}}/para/{{pid}}</a></p>
      <p>Para abrirlos a medianoche, entra a tu mismo link,
      dale a <b>Abrir mis regalos</b> y pon tu contraseña.</p>
    </div>
    """, nombre=nombre, base=base, pid=pid)

@app.route("/para/<pid>", methods=["GET", "POST"])
def para(pid):
    d = cargar()
    p = d["personas"].get(pid)
    if not p:
        abort(404)
    if request.method == "POST":
        p["deseos"].append({
            "de": request.form["de"].strip()[:40],
            "mensaje": request.form["mensaje"].strip()[:500],
        })
        guardar(d)
        return render_template_string(CSS + """
        <div class="caja"><h1>🎁 ¡Guardado!</h1>
        <p>Tu deseo para {{nombre}} se abre a medianoche.</p></div>
        """, nombre=p["nombre"])
    return render_template_string(CSS + """
    <div class="caja">
      <h1>🎁 Un regalo para {{nombre}}</h1>
      <p id="cuenta"></p>
      <form method="post">
        <input name="de" placeholder="Tu nombre" maxlength="40" required>
        <textarea name="mensaje" rows="5" placeholder="Escribe tu deseo secreto..." maxlength="500" required></textarea>
        <button>Guardar mi deseo</button>
      </form>
      <p>Ya lleva {{total}} regalo(s) guardado(s).</p>
      <p><a href="/abrir/{{pid}}">¿Eres {{nombre}}? Abrir mis regalos</a></p>
    </div>
    """, nombre=p["nombre"], total=len(p["deseos"]), pid=pid)

@app.route("/abrir/<pid>", methods=["GET", "POST"])
def abrir(pid):
    d = cargar()
    p = d["personas"].get(pid)
    if not p:
        abort(404)
    error = ""
    if request.method == "POST":
        if not check_password_hash(p["contra"], request.form["contra"]):
            error = "Contraseña incorrecta."
        else:
            abierto = datetime.now(timezone(timedelta(hours=-7))) >= META
            return render_template_string(CSS + """
            <div class="caja">
              <h1>🥂 Tus regalos, {{nombre}}</h1>
              <p id="cuenta"></p>
              {% if not abierto %}
                <p>Tienes <b>{{total}}</b> regalo(s) esperando. Se abren a medianoche.</p>
              {% elif not deseos %}
                <p>Todavía no te dejaron regalos.</p>
              {% else %}
                {% for x in deseos %}
                  <div class="regalo"><b>{{x.de}}</b><p>{{x.mensaje}}</p></div>
                {% endfor %}
              {% endif %}
            </div>
            """, nombre=p["nombre"], total=len(p["deseos"]),
                 deseos=p["deseos"], abierto=abierto)
    return render_template_string(CSS + """
    <div class="caja">
      <h1>🔒 Regalos de {{nombre}}</h1>
      <p>{{error}}</p>
      <form method="post">
        <input name="contra" type="password" placeholder="Tu contraseña" required>
        <button>Abrir mis regalos</button>
      </form>
    </div>
    """, nombre=p["nombre"], error=error)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))