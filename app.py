from flask import Flask, request, redirect

app = Flask(__name__)
deseos = []  # aquí se guardan los deseos secretos

HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>El Brindis</title>
<style>
  body { margin:0; font-family: Georgia, serif; background:#f7f1e5; color:#2b2118; text-align:center; }
  h1 { font-size:42px; font-style:italic; margin:40px 20px 10px; }
  h1 span { color:#b08d3e; }
  p { padding:0 25px; line-height:1.5; }
  .cajas { font-size:70px; margin:35px 0; }
  .cajas span { cursor:pointer; display:inline-block; transition:.2s; }
  .cajas span:hover { transform:scale(1.15) rotate(-5deg); }
  #cuenta { display:flex; justify-content:center; gap:25px; margin:30px 0; }
  #cuenta b { font-size:42px; display:block; }
  #cuenta small { letter-spacing:2px; }
  form { background:white; margin:20px; padding:20px; border-radius:20px; }
  input, textarea { width:90%; padding:12px; margin:8px 0; border:1px solid #ddd; border-radius:12px; font-size:16px; }
  button { width:95%; padding:15px; border:0; border-radius:30px; background:#2b2118; color:white; font-size:17px; cursor:pointer; }
</style>
</head>
<body>
  <p><i>El Brindis</i> 🥂</p>
  <h1>Buenos deseos secretos<br><span>para Año Nuevo</span></h1>
  <p>Toca una caja, deja tu deseo y se abrirá el 1 de enero a medianoche.</p>

  <div class="cajas">
    <span onclick="elegir()">🎁</span>
    <span onclick="elegir()">🥂</span>
    <span onclick="elegir()">🎁</span>
  </div>

  <p>Faltan para abrir los mensajes</p>
  <div id="cuenta">
    <div><b id="d">0</b><small>DÍAS</small></div>
    <div><b id="h">0
    </b><small>HORAS</small></div>
    <div><b id="m">0</b><small>MIN</small></div>
    <div><b id="s">0</b><small>SEG</small></div>
  </div>

  <form method="POST" action="/deseo" id="formulario">
    <h3>Deja tu deseo secreto</h3>
    <input name="nombre" placeholder="Tu nombre" required>
    <textarea name="mensaje" placeholder="Escribe tu buen deseo..." required></textarea>
    <button>Guardar mi deseo</button>
  </form>

  <p>Ya van {{ total }} deseos guardados</p>

<script>
function elegir() {
  document.getElementById("formulario").scrollIntoView({behavior:"smooth"});
}
function actualizar() {
  const ahora = new Date();
  let meta = new Date(ahora.getFullYear() + 1, 0, 1, 0, 0, 0);
  let dif = meta - ahora;
  document.getElementById("d").textContent = Math.floor(dif / 86400000);
  document.getElementById("h").textContent = Math.floor(dif / 3600000) % 24;
  document.getElementById("m").textContent = Math.floor(dif / 60000) % 60;
  document.getElementById("s").textContent = Math.floor(dif / 1000) % 60;
}
setInterval(actualizar, 1000);
actualizar();
</script>
</body>
</html>
"""

@app.route("/")
def inicio():
    return HTML.replace("{{ total }}", str(len(deseos)))

@app.route("/deseo", methods=["POST"])
def guardar():
    deseos.append({
        "nombre": request.form["nombre"],
        "mensaje": request.form["mensaje"]
    })
    print("Nuevo deseo:", deseos[-1])
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)