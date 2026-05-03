# XinkaScript - Analizador Lexico
# Este archivo se encarga de leer el codigo y separarlo en tokens
# Lo hice usando expresiones regulares con el modulo re de Python
# Cada token representa la unidad minima del lenguaje

import re

# Palabras reservadas de XinkaScript inspiradas en el idioma Xinka de Guatemala
PALABRAS_RESERVADAS = {
    'maku':    'INICIO',        # inicio del programa - casa/hogar
    'hurak':   'TIPO_STRING',   # variable de texto - hombre/persona
    'ayapa':   'TIPO_VAR',      # variable general - cosa/objeto
    'tumaki':  'TIPO_FLOAT',    # variable decimal - precio/valor
    'tumin':   'TIPO_INT',      # variable entera - dinero/contar
    'pari':    'CONSTANTE',     # constante - sol/dia
    'hin':     'SI',            # condicional if - si (condicion)
    'luxu':    'SINO',          # alternativa else - encontrar
    'akuk':    'MIENTRAS',      # bucle while - correr/caminar
    'pulay':   'IMPRIMIR',      # imprimir en pantalla - hacer/ejecutar
    'hunih':   'LEER',          # leer entrada del usuario - leer
    'huluh':   'VERDADERO',     # booleano true - verdad/verdadero
    'man':     'FALSO',         # booleano false - no/negacion
    'matsi':   'FUNCION',       # declarar funcion - juntar/unir
    'melti':   'RETORNO',       # retorno de funcion - regresar
    'uy':      'NULO',          # valor nulo - agua/purificar
    'merxe':   'ROMPER',        # romper ciclo break - romper
    'tziriri': 'SUMA_OP',       # operacion suma - ruido de juntar
    'sumu':    'VACIO',         # vacio null - negro/oscuro
    'mali':    'ERROR_CATCH',   # manejo de errores - ayuda
}

# Patrones de tokens usando expresiones regulares
# El orden importa: los mas especificos van primero
TOKEN_SPEC = [
    ('COMENTARIO',    r'//[^\n]*'),
    ('DECIMAL',       r'\d+\.\d+'),
    ('ENTERO',        r'\d+'),
    ('CADENA',        r'"[^"]*"'),
    ('IGUAL_IGUAL',   r'=='),
    ('DIFERENTE',     r'!='),
    ('MAYOR_IGUAL',   r'>='),
    ('MENOR_IGUAL',   r'<='),
    ('MAYOR',         r'>'),
    ('MENOR',         r'<'),
    ('ASIGNAR',       r'='),
    ('SUMA',          r'\+'),
    ('RESTA',         r'-'),
    ('MULT',          r'\*'),
    ('DIV',           r'/'),
    ('LPAREN',        r'\('),
    ('RPAREN',        r'\)'),
    ('LLAVE_AB',      r'\{'),
    ('LLAVE_CI',      r'\}'),
    ('PUNTO_COMA',    r';'),
    ('COMA',          r','),
    ('IDENTIFICADOR', r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('NUEVA_LINEA',   r'\n'),
    ('ESPACIO',       r'[ \t]+'),
    ('ERROR_LEX',     r'.'),
]

PATRON_MAESTRO = '|'.join(
    f'(?P<{nombre}>{patron})' for nombre, patron in TOKEN_SPEC
)

# Clase que representa un token con su informacion completa
class Token:
    def __init__(self, tipo, valor, linea, columna):
        self.tipo    = tipo
        self.valor   = valor
        self.linea   = linea
        self.columna = columna

    def to_dict(self):
        return {
            'tipo':    self.tipo,
            'valor':   self.valor,
            'linea':   self.linea,
            'columna': self.columna,
        }

# Funcion principal: recibe el codigo fuente y devuelve tokens, errores y tabla de simbolos
def analizar(codigo):
    tokens         = []
    errores        = []
    tabla_simbolos = {}
    linea          = 1
    inicio_linea   = 0
    ultimo_tipo    = None

    for mo in re.finditer(PATRON_MAESTRO, codigo):
        tipo  = mo.lastgroup
        valor = mo.group()
        col   = mo.start() - inicio_linea + 1

        if tipo == 'ESPACIO':
            continue
        if tipo == 'COMENTARIO':
            continue
        if tipo == 'NUEVA_LINEA':
            linea += 1
            inicio_linea = mo.end()
            continue

        if tipo == 'IDENTIFICADOR':
            if valor in PALABRAS_RESERVADAS:
                tipo = PALABRAS_RESERVADAS[valor]
                # Guardo el tipo de dato para asignarlo a la siguiente variable
                if tipo in ('TIPO_INT', 'TIPO_FLOAT', 'TIPO_STRING', 'TIPO_VAR', 'CONSTANTE'):
                    ultimo_tipo = tipo
            else:
                # Si no es reservada la agrego a la tabla de simbolos con su tipo
                if valor not in tabla_simbolos:
                    tabla_simbolos[valor] = {
                        'nombre':  valor,
                        'tipo':    ultimo_tipo if ultimo_tipo else 'identificador',
                        'linea':   linea,
                        'columna': col,
                        'valor':   None,
                    }
                ultimo_tipo = None

        # Caracter no reconocido por el lenguaje, es un error lexico
        if tipo == 'ERROR_LEX':
            errores.append({
                'tipo':        'Error Lexico',
                'descripcion': f"Caracter no permitido: '{valor}'",
                'linea':       linea,
                'columna':     col,
            })
            continue

        tokens.append(Token(tipo, valor, linea, col))

    return tokens, errores, tabla_simbolos