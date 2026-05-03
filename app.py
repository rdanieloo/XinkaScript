# XinkaScript - Servidor web con Flask
# Este archivo conecta el compilador con la interfaz web
# Recibe el codigo, lo analiza y devuelve los resultados en JSON

from flask import Flask, render_template, request, jsonify
from lexer  import analizar
from parser import parsear

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compilar', methods=['POST'])
def compilar():
    datos  = request.get_json()
    codigo = datos.get('codigo', '')

    # Analisis lexico: obtengo tokens, errores lexicos y tabla de simbolos
    tokens, errores_lex, tabla_simbolos = analizar(codigo)

    # Analisis sintactico: obtengo el arbol, errores sintacticos y si hubo error
    arbol, errores_sin, hay_error = parsear(tokens)

    todos_errores = errores_lex + errores_sin

    return jsonify({
        'tokens':         [t.to_dict() for t in tokens],
        'errores':        todos_errores,
        'tabla_simbolos': list(tabla_simbolos.values()),
        'arbol':          arbol.to_dict(),
        'hay_error':      hay_error or len(errores_lex) > 0,
    })

if __name__ == '__main__':
    app.run(debug=True)