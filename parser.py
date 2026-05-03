# XinkaScript - Analizador Sintactico
# Uso descenso recursivo para verificar que el codigo siga la gramatica del lenguaje
# Cada funcion representa una regla de la gramatica BNF
# Si hay errores sintacticos los registro y el arbol solo muestra lo que esta correcto

# Nodo del arbol de derivacion
class Nodo:
    def __init__(self, tipo, valor=None):
        self.tipo   = tipo
        self.valor  = valor
        self.hijos  = []
        self.valido = True  # indica si este nodo se construyo sin errores

    def agregar(self, hijo):
        if hijo is not None:
            self.hijos.append(hijo)
        return self

    def to_dict(self):
        resultado = {'tipo': self.tipo}
        if self.valor is not None:
            resultado['valor'] = self.valor
        # Solo incluyo hijos validos en el arbol
        hijos_validos = [h.to_dict() for h in self.hijos if h is not None and h.valido]
        if hijos_validos:
            resultado['hijos'] = hijos_validos
        return resultado


class Parser:
    def __init__(self, tokens):
        self.tokens  = tokens
        self.pos     = 0
        self.errores = []
        self.hay_error = False  # bandera para saber si hubo algun error

    def token_actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consumir(self, tipo_esperado=None):
        tok = self.token_actual()
        if tok is None:
            if tipo_esperado:
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': f"Se esperaba '{tipo_esperado}' pero el codigo termino inesperadamente",
                    'linea':       '?',
                    'columna':     '?',
                })
                self.hay_error = True
            return None
        if tipo_esperado and tok.tipo != tipo_esperado:
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': f"Se esperaba '{tipo_esperado}' pero se encontro '{tok.tipo}' ('{tok.valor}')",
                'linea':       tok.linea,
                'columna':     tok.columna,
            })
            self.hay_error = True
            return None
        self.pos += 1
        return tok

    def verificar(self, *tipos):
        tok = self.token_actual()
        return tok is not None and tok.tipo in tipos

    # Programa -> maku { instrucciones }
    def parsear_programa(self):
        raiz = Nodo('programa')

        if not self.verificar('INICIO'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "El programa debe iniciar con 'maku'",
                'linea':       tok.linea if tok else '?',
                'columna':     1,
            })
            self.hay_error = True
            # Intento recuperarme buscando una llave de apertura
            while self.token_actual() and not self.verificar('LLAVE_AB'):
                self.pos += 1
        else:
            tok_inicio = self.consumir('INICIO')
            raiz.agregar(Nodo('inicio', tok_inicio.valor))

        if not self.verificar('LLAVE_AB'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Se esperaba '{' despues de maku",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            return raiz

        self.consumir('LLAVE_AB')
        bloque = Nodo('bloque')

        while self.token_actual() is not None and not self.verificar('LLAVE_CI'):
            inst = self.parsear_instruccion()
            if inst is not None:
                bloque.agregar(inst)

        if not self.verificar('LLAVE_CI'):
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '}' para cerrar el bloque principal del programa (maku)",
                'linea':       '?',
                'columna':     '?',
            })
            self.hay_error = True
        else:
            self.consumir('LLAVE_CI')

        raiz.agregar(bloque)
        return raiz

    def parsear_instruccion(self):
        tok = self.token_actual()
        if tok is None:
            return None

        if tok.tipo == 'IMPRIMIR':
            return self.parsear_imprimir()
        elif tok.tipo == 'LEER':
            return self.parsear_leer()
        elif tok.tipo in ('TIPO_INT', 'TIPO_FLOAT', 'TIPO_STRING', 'TIPO_VAR'):
            return self.parsear_declaracion()
        elif tok.tipo == 'CONSTANTE':
            return self.parsear_constante()
        elif tok.tipo == 'SI':
            return self.parsear_si()
        elif tok.tipo == 'MIENTRAS':
            return self.parsear_mientras()
        elif tok.tipo == 'FUNCION':
            return self.parsear_funcion()
        elif tok.tipo == 'RETORNO':
            return self.parsear_retorno()
        elif tok.tipo == 'ROMPER':
            self.consumir('ROMPER')
            if not self.verificar('PUNTO_COMA'):
                tok2 = self.token_actual()
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': "Falta ';' despues de merxe",
                    'linea':       tok2.linea if tok2 else '?',
                    'columna':     tok2.columna if tok2 else '?',
                })
                self.hay_error = True
            else:
                self.consumir('PUNTO_COMA')
            return Nodo('romper')
        elif tok.tipo == 'IDENTIFICADOR':
            return self.parsear_asignacion()
        else:
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': f"Instruccion no reconocida: '{tok.valor}'",
                'linea':       tok.linea,
                'columna':     tok.columna,
            })
            self.hay_error = True
            self.pos += 1
            return None

    # Declaracion -> tumin|hurak|tumaki|ayapa identificador = expresion ;
    def parsear_declaracion(self):
        nodo     = Nodo('declaracion')
        tipo_tok = self.token_actual()
        self.pos += 1
        nodo.agregar(Nodo('tipo', tipo_tok.tipo))

        id_tok = self.consumir('IDENTIFICADOR')
        if id_tok:
            nodo.agregar(Nodo('identificador', id_tok.valor))
        else:
            nodo.valido = False
            return nodo

        if self.verificar('ASIGNAR'):
            self.consumir('ASIGNAR')
            expr = self.parsear_expresion()
            if expr:
                nodo.agregar(expr)

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' al final de la declaracion",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Constante -> pari identificador = expresion ;
    def parsear_constante(self):
        nodo = Nodo('constante')
        self.consumir('CONSTANTE')

        id_tok = self.consumir('IDENTIFICADOR')
        if id_tok:
            nodo.agregar(Nodo('identificador', id_tok.valor))
        else:
            nodo.valido = False
            return nodo

        if self.verificar('ASIGNAR'):
            self.consumir('ASIGNAR')
            expr = self.parsear_expresion()
            if expr:
                nodo.agregar(expr)

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' al final de la constante pari",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Imprimir -> pulay ( expresion ) ;
    def parsear_imprimir(self):
        nodo = Nodo('imprimir')
        self.consumir('IMPRIMIR')

        if not self.verificar('LPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '(' despues de pulay",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LPAREN')
        expr = self.parsear_expresion()
        if expr:
            nodo.agregar(expr)

        if not self.verificar('RPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ')' para cerrar el pulay",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('RPAREN')

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' al final del pulay",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Leer -> hunih ( identificador ) ;
    def parsear_leer(self):
        nodo = Nodo('leer')
        self.consumir('LEER')

        if not self.verificar('LPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '(' despues de hunih",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LPAREN')
        id_tok = self.consumir('IDENTIFICADOR')
        if id_tok:
            nodo.agregar(Nodo('identificador', id_tok.valor))

        if not self.verificar('RPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ')' en hunih",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('RPAREN')

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' al final de hunih",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Asignacion -> identificador = expresion ;
    def parsear_asignacion(self):
        nodo   = Nodo('asignacion')
        id_tok = self.consumir('IDENTIFICADOR')
        if id_tok:
            nodo.agregar(Nodo('identificador', id_tok.valor))

        if not self.verificar('ASIGNAR'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Se esperaba '=' en la asignacion",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('ASIGNAR')
        expr = self.parsear_expresion()
        if expr:
            nodo.agregar(expr)

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' al final de la asignacion",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Si -> hin ( condicion ) { bloque } [luxu { bloque }]
    def parsear_si(self):
        nodo = Nodo('si')
        self.consumir('SI')

        if not self.verificar('LPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '(' despues de hin",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LPAREN')
        cond = self.parsear_condicion()
        if cond:
            nodo.agregar(cond)

        if not self.verificar('RPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ')' en la condicion del hin",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('RPAREN')

        if not self.verificar('LLAVE_AB'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '{' para abrir el bloque del hin",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LLAVE_AB')
        bloque_si = Nodo('bloque_hin')
        while self.token_actual() and not self.verificar('LLAVE_CI'):
            inst = self.parsear_instruccion()
            if inst:
                bloque_si.agregar(inst)

        if not self.verificar('LLAVE_CI'):
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '}' para cerrar el bloque del hin",
                'linea':       '?', 'columna': '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('LLAVE_CI')

        nodo.agregar(bloque_si)

        # Bloque luxu (else) es opcional
        if self.verificar('SINO'):
            self.consumir('SINO')
            if not self.verificar('LLAVE_AB'):
                tok = self.token_actual()
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': "Falta '{' para abrir el bloque del luxu",
                    'linea':       tok.linea if tok else '?',
                    'columna':     tok.columna if tok else '?',
                })
                self.hay_error = True
                nodo.valido = False
                return nodo

            self.consumir('LLAVE_AB')
            bloque_mo = Nodo('bloque_luxu')
            while self.token_actual() and not self.verificar('LLAVE_CI'):
                inst = self.parsear_instruccion()
                if inst:
                    bloque_mo.agregar(inst)

            if not self.verificar('LLAVE_CI'):
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': "Falta '}' para cerrar el bloque del luxu",
                    'linea':       '?', 'columna': '?',
                })
                self.hay_error = True
                nodo.valido = False
            else:
                self.consumir('LLAVE_CI')

            nodo.agregar(bloque_mo)

        return nodo

    # Mientras -> akuk ( condicion ) { bloque }
    def parsear_mientras(self):
        nodo = Nodo('mientras')
        self.consumir('MIENTRAS')

        if not self.verificar('LPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '(' despues de akuk",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LPAREN')
        cond = self.parsear_condicion()
        if cond:
            nodo.agregar(cond)

        if not self.verificar('RPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ')' en la condicion del akuk",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('RPAREN')

        if not self.verificar('LLAVE_AB'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '{' para abrir el bloque del akuk",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LLAVE_AB')
        bloque = Nodo('bloque_akuk')
        while self.token_actual() and not self.verificar('LLAVE_CI'):
            inst = self.parsear_instruccion()
            if inst:
                bloque.agregar(inst)

        if not self.verificar('LLAVE_CI'):
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '}' para cerrar el bloque del akuk",
                'linea':       '?', 'columna': '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('LLAVE_CI')

        nodo.agregar(bloque)
        return nodo

    # Funcion -> matsi identificador ( ) { bloque }
    def parsear_funcion(self):
        nodo = Nodo('funcion')
        self.consumir('FUNCION')

        id_tok = self.consumir('IDENTIFICADOR')
        if id_tok:
            nodo.agregar(Nodo('nombre_funcion', id_tok.valor))
        else:
            nodo.valido = False
            return nodo

        if not self.verificar('LPAREN'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '(' en la declaracion de matsi",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LPAREN')
        self.consumir('RPAREN')

        if not self.verificar('LLAVE_AB'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '{' para abrir el bloque de matsi",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
            return nodo

        self.consumir('LLAVE_AB')
        bloque = Nodo('bloque_funcion')
        while self.token_actual() and not self.verificar('LLAVE_CI'):
            inst = self.parsear_instruccion()
            if inst:
                bloque.agregar(inst)

        if not self.verificar('LLAVE_CI'):
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta '}' para cerrar el bloque de matsi",
                'linea':       '?', 'columna': '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('LLAVE_CI')

        nodo.agregar(bloque)
        return nodo

    # Retorno -> melti expresion ;
    def parsear_retorno(self):
        nodo = Nodo('retorno')
        self.consumir('RETORNO')
        expr = self.parsear_expresion()
        if expr:
            nodo.agregar(expr)

        if not self.verificar('PUNTO_COMA'):
            tok = self.token_actual()
            self.errores.append({
                'tipo':        'Error Sintactico',
                'descripcion': "Falta ';' despues de melti",
                'linea':       tok.linea if tok else '?',
                'columna':     tok.columna if tok else '?',
            })
            self.hay_error = True
            nodo.valido = False
        else:
            self.consumir('PUNTO_COMA')

        return nodo

    # Condicion -> expresion operador expresion
    def parsear_condicion(self):
        nodo = Nodo('condicion')
        izq  = self.parsear_expresion()
        if izq:
            nodo.agregar(izq)

        ops = ('IGUAL_IGUAL','DIFERENTE','MAYOR','MENOR','MAYOR_IGUAL','MENOR_IGUAL')
        if self.verificar(*ops):
            op_tok = self.token_actual()
            self.pos += 1
            nodo.agregar(Nodo('operador', op_tok.valor))
        else:
            tok = self.token_actual()
            if tok and not self.verificar('RPAREN'):
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': f"Se esperaba operador de comparacion pero se encontro '{tok.valor}'",
                    'linea':       tok.linea,
                    'columna':     tok.columna,
                })
                self.hay_error = True

        der = self.parsear_expresion()
        if der:
            nodo.agregar(der)

        return nodo

    # Expresion -> termino ( (+|-) termino )*
    def parsear_expresion(self):
        nodo = self.parsear_termino()
        while self.verificar('SUMA', 'RESTA'):
            op_tok = self.token_actual()
            self.pos += 1
            der   = self.parsear_termino()
            padre = Nodo('operacion', op_tok.valor)
            padre.agregar(nodo)
            padre.agregar(der)
            nodo  = padre
        return nodo

    # Termino -> factor ( (*|/) factor )*
    def parsear_termino(self):
        nodo = self.parsear_factor()
        while self.verificar('MULT', 'DIV'):
            op_tok = self.token_actual()
            self.pos += 1
            der   = self.parsear_factor()
            padre = Nodo('operacion', op_tok.valor)
            padre.agregar(nodo)
            padre.agregar(der)
            nodo  = padre
        return nodo

    # Factor -> numero | cadena | booleano | identificador | ( expresion )
    def parsear_factor(self):
        tok = self.token_actual()
        if tok is None:
            return None

        if tok.tipo == 'ENTERO':
            self.pos += 1
            return Nodo('entero', tok.valor)
        elif tok.tipo == 'DECIMAL':
            self.pos += 1
            return Nodo('decimal', tok.valor)
        elif tok.tipo == 'CADENA':
            self.pos += 1
            return Nodo('cadena', tok.valor)
        elif tok.tipo == 'VERDADERO':
            self.pos += 1
            return Nodo('booleano', 'huluh')
        elif tok.tipo == 'FALSO':
            self.pos += 1
            return Nodo('booleano', 'man')
        elif tok.tipo == 'NULO':
            self.pos += 1
            return Nodo('nulo', 'uy')
        elif tok.tipo == 'VACIO':
            self.pos += 1
            return Nodo('vacio', 'sumu')
        elif tok.tipo == 'IDENTIFICADOR':
            self.pos += 1
            return Nodo('identificador', tok.valor)
        elif tok.tipo == 'LPAREN':
            self.consumir('LPAREN')
            expr = self.parsear_expresion()
            if not self.verificar('RPAREN'):
                self.errores.append({
                    'tipo':        'Error Sintactico',
                    'descripcion': "Falta ')' para cerrar la expresion entre parentesis",
                    'linea':       tok.linea,
                    'columna':     tok.columna,
                })
                self.hay_error = True
            else:
                self.consumir('RPAREN')
            return expr
        else:
            return None


def parsear(tokens):
    parser = Parser(tokens)
    arbol  = parser.parsear_programa()
    # Si hubo errores marco el arbol para que el frontend sepa
    return arbol, parser.errores, parser.hay_error