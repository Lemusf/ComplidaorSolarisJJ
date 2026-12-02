import re

class SinLex:
    def __init__(self, archivo):
        self.num={'0','1','2','3','4','5','6','7','8','9'}
        self.let={'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z'}
        self.oper={'+','-','*','/','='}
        self.simb={'&&',',',';','"'}
        self.iniFin={"Begin","End"}
        self.tipoDato={"Ent","Dec","Ban","Sim","Sen"}
        self.entSal={"Entrada","Salida"}
        self.bol={"True","False"}
        self.tok=[]
        self.tiTok=[]
        self.linTok=[]
        self.repTok=[]
        self.tokComp=[]
        self.numero=[] # Esta es la q uso para guarda los tokes numeros
        self.linComp=[]
        self.tipoVar=[] # estas 3 las llena el semantico (tabla de variables)
        self.varTipo= []
        self.linVar= []
        with open(archivo, "r", encoding="utf-8") as f:
            self.lineas = f.readlines()

    def tokencitps(self):
        tokLin=[]
        for self.nLinea, linea in enumerate(self.lineas, start=1):
            self.tokens = []
            self.tokenA = ""
            i = 0
            while i < len(linea):
                if i + 1 < len(linea):
                    if linea[i] == '&' and linea[i+1] == '&':
                        if self.tokenA:
                            self.tokens.append(self.tokenA)
                            self.tokComp.append(self.tokenA)
                            self.linComp.append(self.nLinea)
                            self.tokenA = ""
                        self.tokens.append('&&')
                        self.tokComp.append('&&')
                        self.linComp.append(self.nLinea)
                        break
                if linea[i] == '"':
                    j = linea.find('"', i + 1)
                    if j == -1:
                        if self.tokenA:
                            self.tokens.append(self.tokenA)
                            self.tokComp.append(self.tokenA)
                            self.linComp.append(self.nLinea)
                            self.tokenA = ""
                        self.tokens.append('"')
                        self.tokComp.append('"')
                        self.linComp.append(self.nLinea)
                        break
                    else:
                        if self.tokenA:
                            self.tokens.append(self.tokenA)
                            self.tokComp.append(self.tokenA)
                            self.linComp.append(self.nLinea)
                            self.tokenA = ""
                        self.tokens.append('"')
                        self.tokComp.append('"')
                        self.linComp.append(self.nLinea)   
                        self.tokens.append('"')
                        self.tokComp.append('"')
                        self.linComp.append(self.nLinea)
                        i = j + 1
                        continue
                if linea[i].isspace():
                    if self.tokenA:
                        self.tokens.append(self.tokenA)
                        self.tokComp.append(self.tokenA)
                        self.linComp.append(self.nLinea)
                        self.tokenA = ""
                else:
                    self.tokenA += linea[i]
                i += 1
            if self.tokenA:
                self.tokens.append(self.tokenA)
                self.tokComp.append(self.tokenA)
                self.linComp.append(self.nLinea)
            print(f"Línea {self.nLinea}: {self.tokens}")
            tokLin.append((self.nLinea,self.tokens))
        return tokLin

    def anac(self):
        ban = 0
        for self.nLinea, self.tokens in self.tokencitps():
            for self.token in self.tokens:
                ban = 0
                self.tipo=""
                while ban == 0:
                    ban = self.operadores(self.token)
                    if ban == 1:
                        self.tipo="Operador"
                    if ban == 0:
                        ban = self.simbo(self.token)
                        if ban == 1:
                            self.tipo="Caracter"
                    if ban == 0:
                        ban = self.palaR(self.token)
                        if ban == 1:
                            self.tipo="Palabra Reservada"
                    if ban == 0:
                        ban = self.numeros(self.token)
                        if ban == 1:
                            self.numero.append(self.token)
                            self.tipo="Caracter"
                    if ban == 0:
                        ban = self.numeroDec(self.token)
                        if ban == 1:
                            self.tipo="Caracter"
                            self.numero.append(self.token)
                    if ban == 0:
                        ban = self.variables(self.token)
                        if ban == 1:
                            self.tipo="Identificador"
                    if ban != 1: # si numeroDec o variables dieron 2 tambien entra, si no se quedaba sin tipo
                        token = self.token
                        encNum = 0
                        for c in token:
                            if c in self.num:
                                encNum = 1
                                break

                        encLet = 0
                        for c in token:
                            if c in self.let:
                                encLet = 1
                                break
                        # puntin = '.' in token
                        if encLet and encNum:
                            self.tipo = "Error de variable: mezcla letras y números"
                        elif encNum and not encLet:
                            self.tipo = "Error de número"
                        elif encLet and not encNum:
                            self.tipo = "Error de variable"
                        else:
                            self.tipo = "Símbolo desconocido"
                        print(self.tipo, " ",self.token," en línea ",self.nLinea)
                        ban = 2
                if self.token not in self.tok:
                    self.tok.append(self.token)
                    self.tiTok.append(self.tipo)
                    self.linTok.append(self.nLinea)
                    self.repTok.append([])
                else:
                    pos=self.tok.index(self.token)
                    self.repTok[pos].append(self.nLinea)

    def operadores(self,token):
        ban=0
        self.long=len(token)
        if self.long>1:
            ban=1
        for t in range(self.long):
            caracter=token[t]
            if caracter in self.oper and ban==0:
                pass
                # print(f"  operador: {caracter}") no quitarrr
            elif caracter in self.oper and ban==1:
                return 0
            else:
                return 0
        return 1

    def simbo(self,token):
        # Nota pra mi, revisar si debo incluir el coso de igual aqui o em oper
        if token in self.simb:
            return 1
        else:
            return 0


    def palaR(self,token):
        if token in self.iniFin:
            return 1
        elif token in self.entSal:
            return 1
        elif token in self.bol :
            return 1
        elif token in self.tipoDato :
            # las variables con su tipo ya no se guardan aqui, eso lo hace el semantico
            return 1
        else:
            return 0


    def numeros(self,token):
        if len(token) > 1 and token[0] == '-':
            token = token[1:]
        self.long=len(token)
        for t in range(self.long):
            caracter=token[t]
            if caracter in self.num:
                pass
            else:
                return 0
        return 1

    def numeroDec(self,token):
        ban=0
        b=0
        if len(token) > 1 and token[0] == '-':
            token = token[1:]
        self.long=len(token)
        if token=='.':
            print("  Carácter inválido ",token," en línea ",self.nLinea)
            return 2
        elif token[0]=='.':
            print("  Error, incluye puntos donde no debería en ",token," en línea ",self.nLinea)
            return 2
        elif token[self.long-1]=='.': # Si me da tiem´p regresar a revisar esta
            print("  Error, incluye puntos donde no debería en ",token," en línea ",self.nLinea)
            return 2
        else:
            for t in range(self.long):
                caracter=token[t]
                if caracter in self.num:
                    b=1 
                elif caracter=='.' and ban==0:
                    ban=1
                elif caracter=='.' and ban==1:
                    print("  Error de número decimal puntos extra ",token," en línea ",self.nLinea)
                    return 2
                elif ban == 1 and caracter not in self.num:
                    print("  Error de número decimal: carácter inválido ",token," en línea ",self.nLinea)
                    return 2
                elif caracter not in self.num and b==1 and caracter not in self.let:
                    print("  Error de número decimal: carácter inválido ",token," en línea ",self.nLinea)
                    return 2
                else:
                    return 0
            
            return 1

    def variables(self,token):
        self.long=len(token)
        for t in range(self.long):
            caracter=token[t]
            if caracter in self.let:
                pass
            else:
                if caracter in self.num:
                    print("  Error de variable: contiene dígitos ",token," en línea ",self.nLinea)
                else:
                    print("  Error de token no valido en ",token," en línea ",self.nLinea)
                return 2
        return 1
    
    
class Sinta: # Ahora si asui comienxa el sintactico esq ocupo de arriba

    def __init__(self,sinLex):
        self.linComp = sinLex.linComp
        self.sinLex = sinLex
        self.tok = sinLex.tok
        self.tiTok = sinLex.tiTok
        self.linTok = sinLex.linTok
        self.repTok = sinLex.repTok
        self.numero = sinLex.numero
        self.tokComp = sinLex.tokComp
        self.var=[]
        
    
    def variable(self):
        c=0
        for i in self.tiTok:
            if self.tiTok[c]=='Identificador':
                self.var.append(self.tok[c])
            c+=1
    def verA(self):
        # en programas largos la pila a crece mucho y el recorrido se hacia de GBs, nomas se ven las ultimas
        if len(self.a) > 12:
            return ["..."] + self.a[len(self.a)-12:]
        return self.a

    def cvar(self):
        #hech dormid revosala
        if self.ind + 1 >= self.long:
            return 1
        c = self.ind + 1
        cvars = 0
        while c < self.long:
            if self.tokComp[c] == ';':
                break
            if self.tokComp[c] in self.var:
                cvars = cvars + 1
            c = c + 1
        return cvars
    def gram(self): # Acuerdme revisar aqui si hay algo mal en alalisis porfa
        # Hay qu revisar que lo haya copiado igual al dela librta a er si no se me fue algo porfi
        self.gramatica = [
            [1,"prinFin",["Begin","codigo","End"]],
            [2,"prinFin",["Begin","codigo","End","comentario"]],
            [1,"codigo", ["decVar","codigo"]],
            [2,"codigo", ["datoValor","codigo"]],
            [3,"codigo", ["pedValor","codigo"]],
            [4,"codigo", ["operacion","codigo"]],
            [5,"codigo", ["salida","codigo"]],
            [6,"codigo", ["decVar"]],
            [7,"codigo", ["datoValor"]],
            [8,"codigo", ["pedValor"]],
            [9,"codigo", ["operacion"]],
            [10,"codigo", ["salida"]],
            [1,"decVar",["tipoDato","nomVar",";"]],
            [2,"decVar",["tipoDato","listVar",";"]],
            [3,"decVar",["tipoDato","nomVar",";","decVar"]],
            [4,"decVar",["tipoDato","listVar",";","decVar"]],
            [1,"listVar",["nomVar",",","nomVar"]],
            [2,"listVar",["nomVar",",","listVar"]],
            [1,"tipoDato",["Ent"]],
            [2,"tipoDato",["Dec"]],
            [3,"tipoDato",["Ban"]],
            [4,"tipoDato",["Sim"]],
            [5,"tipoDato",["Sen"]],
            [1,"nomVar", ["a-z"]], # Nota paea mi, aqui voy a buscar las variables en mi lista
            [2,"nomVar",["a-z","nomVar"]],
            [1,"datoValor",["nomVar","=","numero",";"]],
            [2,"datoValor",["nomVar","=","numero",";","datoValor"]],
            [3,"datoValor",["nomVar","=","cadena",";"]],
            [4,"datoValor",["nomVar","=","cadena",";","datoValor"]],
            [5,"datoValor",["nomVar","=","True",";"]],
            [6,"datoValor",["nomVar","=","True",";","datoValor"]],
            [7,"datoValor",["nomVar","=","False",";"]],
            [8,"datoValor",["nomVar","=","False",";","datoValor"]],
            [9,"datoValor",["nomVar","=","concat",";"]],
            [10,"datoValor",["nomVar","=","concat",";","datoValor"]],
            [1,"numero",["0-9"]],
            [2,"numero",["0-9","numero"]],
            [3,"numero",["0-9",".","0-9"]],
            [4,"numero",["0-9",".","numero"]],
            [1,"cadena",['"','"']],
            [1,"pedValor",["Entrada","nomVar","=","cadena",";"]],
            [2,"pedValor",["Entrada","nomVar","=","cadena",";","pedValor"]],
            [1,"operacion",["nomVar","=","expr",";"]],
            [2,"operacion",["nomVar","=","expr",";","operacion"]],
            [1,"expr",["termino"]],
            [2,"expr",["termino","opSuma","expr"]],
            [1,"termino",["operando"]],
            [2,"termino",["operando","opMul","termino"]],
            [1,"operando",["nomVar"]],
            [2,"operando",["numero"]],
            [1,"opSuma",["+"]],
            [2,"opSuma",["-"]],
            [1,"opMul",["*"]],
            [2,"opMul",["/"]],
            [1,"salida",["Salida","=","cadena",";"]],
            [2,"salida",["Salida","=","cadena",";","salida"]],
            [3,"salida",["Salida","=","cadena",",","nomVar",";"]],
            [4,"salida",["Salida","=","cadena",",","nomVar",";","salida"]],
            [5,"salida",["Salida","=","concat",";"]],
            [6,"salida",["Salida","=","concat",";","salida"]],
            [1,"concat",["cadena","+","masCat"]],
            [2,"concat",["nomVar","+","cadena"]],
            [3,"concat",["nomVar","+","cadena","+","masCat"]],
            [1,"masCat",["elemCad"]],
            [2,"masCat",["elemCad","+","masCat"]],
            [1,"elemCad",["cadena"]],
            [2,"elemCad",["nomVar"]],
            [1,"comentario", ["&&"]],
            [2,"comentario", ["&&","comentario"]]
        ] # Nota pra mi, debo organizar bien esto pq me pierdo
 
        self.nt=['prinFin','codigo','decVar','tipoDato','nomVar','datoValor','numero','cadena','pedValor','operacion','expr','termino','operando','opSuma','opMul','salida','comentario','concat','masCat','elemCad','listVar']
        self.term=["Begin","End","Ent","Dec","Ban","Sim","Sen","Entrada","Salida","True","False",";",",","=","+","-","*","/","&&",".",'"']
        # Son solo pruebas por ahora, borralo si loq uires dejar asi.
    def anali(self):
        
        self.indEror = -1
        self.esperados = []
        self.msgErrorMax = ""
        self.reg='0'
        self.edcad=0
        self.ed='n' #Notra para mi, aqui va solo s,n,r o t o e
        self.ind=0
        self.a=['ε'] # Nota para mi, no entendi el significado pero es lo de el centro cad
        self.b=['prinFin','#'] # Aqui creo q va la graamatica 
        print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
        self.a=[]
        self.long=len(self.tokComp)
        #print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
        self.visto = set() # estados (ind, pila b) q ya se probaron
        while self.edcad==0:
            # si ya estuve en este mismo punto con la misma pila es q ese camino no jalo,
            # me regreso de una vez, si no se queda probando todas las combinaciones y se traba
            if self.ed=='n':
                estado = (self.ind, tuple(self.b))
                if estado in self.visto:
                    self.ed='r'
                    continue
                self.visto.add(estado)
            if self.ed=='n' and self.b[0]=='decVar':
                self.b.pop(0)
                cvars = self.cvar()
                numGr = 2 if cvars >= 2 else 1
                c = 0
                while c < len(self.gramatica):
                    if self.gramatica[c][1] == 'decVar' and self.gramatica[c][0] == numGr:
                        self.a.append('decVar' + str(numGr))
                        self.b = self.gramatica[c][2] + self.b
                        break
                    c = c + 1
                print(" decVar directo a produccion ", numGr)
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                continue  
            #intento de meter var y numero
            if self.ed=='n' and self.b[0]=='nomVar':
                self.encontrado=-1
                if self.ind<self.long:
                    c=0
                    while c<len(self.var):
                        if self.var[c]==self.tokComp[self.ind]:
                            self.encontrado=c
                            break
                        c=c+1
                if self.encontrado!=-1:
                    self.b.pop(0)
                    self.a.append('nomVar'+str(self.encontrado+1))
                    self.ind=self.ind+1
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                else: # Cambios de Juan
                    self.ed='r'
                    
                    if self.ind > self.indEror:
                        self.indEror = self.ind
                        self.esperados = []
                    if self.ind == self.indEror:
                        self.esperados.append('VARIABLE')
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                continue
            elif self.ed=='n' and self.b[0]=='numero':
                self.encontrado=-1
                if self.ind<self.long:
                    c=0
                    while c<len(self.numero):
                        if self.numero[c]==self.tokComp[self.ind]:
                            self.encontrado=c
                            break
                        c=c+1
                if self.encontrado!=-1:
                    self.b.pop(0)
                    self.a.append('numero'+str(self.encontrado+1))
                    self.ind=self.ind+1
                    print(" numero reconocido ")
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                else:#Aqui tambien (yo cambie)
                    self.ed='r'
                    if self.ind > self.indEror:   
                        self.indEror = self.ind
                        self.esperados = []
                    if self.ind == self.indEror:
                        self.esperados.append('NUMERO')
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                
                continue    
            # Aqui analisis de rrgal uno ( debo agg lo de var y numeros de lexico)
            if self.ed=='n' and self.b[0] in self.nt:
                self.actual=self.b[0]
                self.b.pop(0)
                c=0
                while c<len(self.gramatica):
                    if self.gramatica[c][1]==self.actual:
                        if self.gramatica[c][0]==1:
                            self.a.append(self.actual+str(self.gramatica[c][0]))
                            self.tota=self.gramatica[c][2]
                            self.b=self.tota+self.b
                            break
                    c+=1
                print(" Regla 1 usada ")
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
            # Este es el de regla dos ( debo agg lo de var y numeros de lexico)
            elif self.ed=='n' and self.ind<self.long and self.tokComp[self.ind]==self.b[0]: 
                self.a.append(self.b[0])
                self.b.pop(0)
                self.ind=self.ind+1
                print(" Regla 2 usada ")
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
            # Aqi regla tres (sepa si este bien, ya me esrese help)
            elif self.ed=='n' and self.ind==self.long and self.b[0]=='#':
                self.ed='t'
                self.ind=self.ind+1
                self.edcad=1
                print(" Regla 3 usada ")
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                print(" CADENA ACEPTADA ")
            elif self.ed=='n' and self.ind==self.long:
                # se acabaron los tokens, guardo lo q faltaba
                self.ed='r'
                if self.ind > self.indEror:
                    self.indEror = self.ind
                    self.esperados = []
                if self.ind == self.indEror:
                    self.esperados.append(self.b[0])
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
            # Regla 4 puse exactmente lo contrario a la dps
            elif self.ed=='n' and self.ind<self.long and self.tokComp[self.ind]!=self.b[0]:
                self.ed='r'
                # no coincidio, guardo q se esperaba aqui
                if self.ind > self.indEror:
                    self.indEror = self.ind
                    self.esperados = []
                if self.ind == self.indEror:
                    self.esperados.append(self.b[0])
                print(" Regla 4 usada ")
                print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)

            # Regla 5 est puede qu nos de erorr
            elif self.ed=='r':
                self.aux=self.a[len(self.a)-1]
                self.nomReg=""
                self.numReg=""
                c=0
                while c<len(self.aux):
                    caracter=self.aux[c]
                    if caracter in self.sinLex.num:
                        self.numReg=self.numReg+caracter
                    else:
                        self.nomReg=self.nomReg+caracter
                    c=c+1
                if self.numReg=="" and self.nomReg in self.term:
                    self.a.pop(len(self.a)-1)
                    self.b.insert(0,self.nomReg)
                    self.ind=self.ind-1
                    print(" Regla 5 usada ")
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                elif self.nomReg=='nomVar' or self.nomReg=='numero':
                    self.a.pop(len(self.a)-1)
                    self.b.insert(0,self.nomReg)
                    self.ind=self.ind-1
                    #print(" Retroceso nomVar/numero ") habilitar pra pruebas en cosola
                    print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                # Reglas 6
                elif self.nomReg in self.nt:
                    self.numReg=int(self.numReg)
                    self.sigReg=-1
                    c=0
                    while c<len(self.gramatica):
                        if self.gramatica[c][1]==self.nomReg and self.gramatica[c][0]==self.numReg+1:
                            self.sigReg=c
                            break
                        c=c+1
                    # Regla 6a
                    if self.sigReg!=-1:
                        self.a.pop(len(self.a)-1)
                        c=0
                        while c<len(self.gramatica):
                            if self.gramatica[c][1]==self.nomReg and self.gramatica[c][0]==self.numReg:
                                self.elim=len(self.gramatica[c][2])
                                break
                            c=c+1
                        c=0
                        while c<self.elim:
                            self.b.pop(0)
                            c=c+1
                        self.b=self.gramatica[self.sigReg][2]+self.b
                        self.a.append(self.nomReg+str(self.numReg+1))
                        self.ed='n'
                        print(" Regla 6a usada ")
                        print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                    # Regla 6b
                    elif self.ind==0 and self.nomReg=='prinFin':
                        self.ed='e'
                        self.edcad=1
                        print(" Regla 6b usada ")
                        print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)
                        print(" Cadena rechazada ")
                        
                        if self.indEror < self.long:
                            linea = self.linComp[self.indEror]
                            encontrado = " "+str(self.tokComp[self.indEror])+" "
                        else:
                            linea = self.linComp[len(self.linComp)-1]
                            encontrado = "fin de codigo"
                        # si falto el ; el error es de la linea de antes no de la q sigue
                        if ';' in self.esperados and self.indEror > 0 and self.indEror < self.long:
                            if self.linComp[self.indEror] != self.linComp[self.indEror-1]:
                                linea = self.linComp[self.indEror-1]
                        # si se esperaba End casi siempre es q falto cerrar
                        fiend = 0
                        c = 0
                        while c < len(self.esperados):
                            if self.esperados[c] == 'End':
                                fiend = 1
                            c = c + 1
                        if fiend == 1: # fiend es final con end es var nva
                            msg = "Error en linea "+str(linea)+": "+encontrado+" inesperado. Falta 'End' "
                            if self.indEror < self.long and self.tokComp[self.indEror] == '&&':
                                msg = msg + " (Los comentarios van despues de End )"
                            print(msg)
                        else:
                           
                            openc = 0
                            opsEsp = "" # solo los operadores q si se esperaban
                            tipoenc = 0
                            extr = []
                            c = 0
                            while c < len(self.esperados):
                                e = self.esperados[c]
                                if e=='+' or e=='-' or e=='*' or e=='/':
                                    openc = 1
                                elif e=='Ent' or e=='Dec' or e=='Ban' or e=='Sim' or e=='Sen':
                                    tipoenc = 1
                                else:
                                    rep = 0   # pa q no se repita
                                    d = 0
                                    while d < len(extr):
                                        if extr[d] == e:
                                            rep = 1
                                        d = d + 1
                                    if rep == 0:
                                        extr.append(e)
                                c = c + 1
                            # No pude arreglar el error deq cuando falta el ultimo token me de la otra linea
                            c = 0
                            while c < len(extr):
                                d = 0
                                while d < len(extr)-1:
                                    if extr[d] > extr[d+1]:
                                        aux = extr[d]
                                        extr[d] = extr[d+1]
                                        extr[d+1] = aux
                                    d = d + 1
                                c = c + 1
                            lista = []
                            # nota lo que sigue intenta corregir lo de esperar el siguiente en la pila b pero si no funciona pes regresamos a eso
                            #self.indErrorMax = self.ind
                            #self.msgErrorMax = ("Error en linea ",self.linComp[self.ind],": se encontró " + self.tokComp[self.ind]
                              #      + " pero se esperaba " + self.b[0] + " ") 
                            
                            if openc == 1:
                                ops = ['+','-','*','/']
                                c = 0
                                while c < len(ops):
                                    if ops[c] in self.esperados:
                                        if opsEsp == "":
                                            opsEsp = ops[c]
                                        else:
                                            opsEsp = opsEsp + ", " + ops[c]
                                    c = c + 1
                                lista.append("un operador (" + opsEsp + ")")
                            if tipoenc == 1:
                                lista.append("un tipo de dato (Ent, Dec, Ban, Sim, Sen)")
                            c = 0
                            while c < len(extr):
                                e = extr[c]
                                if e == 'VARIABLE':
                                    e = "una variable"
                                elif e == 'NUMERO':
                                    e = "un numero"
                                elif e == '"':
                                    e = 'una cadena (")'
                                elif e == '#':
                                    e = "fin de programa"
                                elif e == '&&':
                                    e = "un comentario (&&)"
                                else:
                                    e = "'"+e+"'"
                                lista.append(e)
                                c = c + 1
                            texto = ""
                            c = 0
                            while c < len(lista):
                                if c == 0:
                                    texto = lista[c]
                                else:
                                    texto = texto + ", " + lista[c]
                                c = c + 1
                            print("Error en linea "+str(linea)+": "+encontrado+" inesperado. Se esperaba "+texto)
                    # Regla 6c
                    else:
                        self.a.pop(len(self.a)-1)
                        c=0
                        while c<len(self.gramatica):
                            if self.gramatica[c][1]==self.nomReg and self.gramatica[c][0]==self.numReg:
                                self.elim=len(self.gramatica[c][2])
                                break
                            c=c+1
                        c=0
                        while c<self.elim:
                            self.b.pop(0)
                            c=c+1
                        self.b.insert(0,self.nomReg)
                        print(" Regla 6c usada ")
                        print(self.ed,",",self.ind+1,",",self.verA(),",",self.b)

class Semantico: # nO LO MUEVAS DE ARCHIVO, NECESITO LAS TABLAS DE ARRIBA
    def __init__(self,sinLex):
        self.linComp = sinLex.linComp
        self.sinLex = sinLex
        self.tok = sinLex.tok
        self.tiTok = sinLex.tiTok
        self.linTok = sinLex.linTok
        self.repTok = sinLex.repTok
        self.numero = sinLex.numero
        self.tokComp = sinLex.tokComp
        self.tipoVar=sinLex.tipoVar # la tabla de variables se llena aqui (analiSeman)
        self.varTipo= sinLex.varTipo # son las mismas listas del lexico pa q intermedio y optimizacion las vean
        self.linVar = sinLex.linVar
        self.pasos = []
        self.valGuardados = {}
        self.valCad = {}
        self.tipoDestino = ""

    #

    def posVar(self, nomV):
        # posicion de la variable en varTipo (la ultima si se repite), -1 si no esta
        pos = -1
        c = 0
        while c < len(self.varTipo):
            if self.varTipo[c] == nomV:
                pos = c
            c = c + 1
        return pos

    def esTipo(self, tk):
        if tk == "Ent" or tk == "Dec" or tk == "Ban" or tk == "Sim" or tk == "Sen":
            return 1
        return 0

    def esOper(self, tk):
        if tk == "+" or tk == "-" or tk == "*" or tk == "/":
            return 1
        return 0

    def soloLetras(self, tk):
        if len(tk) == 0:
            return 0
        c = 0
        while c < len(tk):
            if tk[c] not in self.sinLex.let:
                return 0
            c = c + 1
        return 1

    def hastaPuntoComa(self):
        # avanza self.ind hasta el ; (se queda parado en el ;)
        while self.ind < self.long and self.tokComp[self.ind] != ";":
            self.ind = self.ind + 1

    # 

    def analiSeman(self):
        self.errSeman = []
        self.ind = 0
        self.long = len(self.tokComp)
        # la tabla se arma conforme se van declarando, asi se sabe si algo se uso antes
        self.varTipo.clear()
        self.tipoVar.clear()
        self.linVar.clear()
        self.valGuardados = {} # lo q vale cada var si se puede saber (pa dividir entre cero)
        self.valCad = {}

        # igual q en intermedio, voy sentencia por sentencia y segun como empieza
        # mando a su revision
        while self.ind < self.long:
            self.tokAct = self.tokComp[self.ind]
            self.linAct = self.linComp[self.ind]

            if self.tokAct == "Begin" or self.tokAct == "End" or self.tokAct == "&&":
                self.ind = self.ind + 1
            elif self.esTipo(self.tokAct) == 1:
                self.revisaDecl()
            elif self.tokAct == "Entrada":
                self.revisaEntrada()
            elif self.tokAct == "Salida":
                self.revisaSalida()
            elif self.posVar(self.tokAct) != -1:
                self.revisaVar()
            elif self.soloLetras(self.tokAct) == 1:
                self.errNoDeclarada(self.tokAct, "la variable " + self.tokAct + " no fue declarada, linea " + str(self.linAct))
                self.hastaPuntoComa()
                self.ind = self.ind + 1
            else:
                self.ind = self.ind + 1

        return self.errSeman

    def revisaDecl(self):
        # Ent a , b ; se meten a la tabla con su tipo y la linea, si ya estaba es duplicada
        tipo = self.tokAct
        self.ind = self.ind + 1
        while self.ind < self.long and self.tokComp[self.ind] != ";":
            nomV = self.tokComp[self.ind]
            if self.soloLetras(nomV) == 1:  # si el nombre esta mal ya lo marco el lexico
                if self.posVar(nomV) != -1:
                    self.errSeman.append("la variable " + nomV + " ya habia sido declarada antes, linea " + str(self.linComp[self.ind]))
                else:
                    self.varTipo.append(nomV)
                    self.tipoVar.append(tipo)
                    self.linVar.append(self.linComp[self.ind])
            self.ind = self.ind + 1
        self.ind = self.ind + 1

    def errNoDeclarada(self, nomV, msg):
        # si si se declara pero mas abajo lo digo, si no va el mensaje normal
        linDec = self.seDeclaraDespues(nomV)
        if linDec != -1:
            self.errSeman.append("la variable " + nomV + " se usa antes de declararse (se declara en la linea " + str(linDec) + "), linea " + str(self.linAct))
        else:
            self.errSeman.append(msg)

    def seDeclaraDespues(self, nomV):
        c = self.ind
        while c < self.long:
            if self.esTipo(self.tokComp[c]) == 1:
                d = c + 1
                while d < self.long and self.tokComp[d] != ";":
                    if self.tokComp[d] == nomV:
                        return self.linComp[d]
                    d = d + 1
            c = c + 1
        return -1

    def revisaEntrada(self):
        # Entrada x = "..." ; reviso q x exista y desde aqui ya tiene valor (pero no se sabe cual)
        self.ind = self.ind + 1
        if self.ind < self.long:
            self.nomV = self.tokComp[self.ind]
            self.decVarBus(self.nomV)
            if self.nomV in self.valGuardados:
                self.valGuardados.pop(self.nomV)
        self.hastaPuntoComa()
        self.ind = self.ind + 1

    def revisaSalida(self):
        # Salida = "..." ;   Salida = "..." , x ;   Salida = "..." + x + ... ;
        self.ind = self.ind + 1
        if self.ind < self.long and self.tokComp[self.ind] == "=":
            self.ind = self.ind + 1
        if self.ind < self.long and self.tokComp[self.ind] == '"':
            self.ind = self.ind + 2
        if self.ind < self.long and self.tokComp[self.ind] == ",":
            self.ind = self.ind + 1
            if self.ind < self.long:
                self.decVarBus(self.tokComp[self.ind])
            self.ind = self.ind + 1
        elif self.ind < self.long and self.tokComp[self.ind] != ";":
            inicio = self.ind
            self.hastaPuntoComa()
            self.checaVarsConcat(self.tokComp[inicio:self.ind])
        self.hastaPuntoComa()
        self.ind = self.ind + 1

    def revisaVar(self):
        # x = lo q sea ; saco lo de la derecha y lo reviso
        self.nomV = self.tokAct
        self.pos = self.posVar(self.nomV)
        self.tipoDest = self.tipoVar[self.pos]
        self.ind = self.ind + 1
        if self.ind < self.long and self.tokComp[self.ind] == "=":
            self.ind = self.ind + 1
        self.inicio = self.ind
        self.hastaPuntoComa()
        self.der = self.tokComp[self.inicio:self.ind]
        self.revisaAsig(self.nomV, self.tipoDest, self.der)
        self.guardaValor(self.nomV, self.der)
        self.ind = self.ind + 1

    def guardaValor(self, nomV, der):
        # lo q vale nomV si se puede calcular, igual q en el arbol (asi a = 5 - 5 ya se sabe q es 0)
        if len(der) == 0 or '"' in der or der[0] == "True" or der[0] == "False":
            if nomV in self.valGuardados:
                self.valGuardados.pop(nomV)
            return
        self.tipoDestino = self.tipoVar[self.posVar(nomV)]
        nodo = self.armaExpr(der)
        valor = nodo["valNum"]
        if nomV in self.valGuardados:
            self.valGuardados.pop(nomV)
        if valor != None:
            if self.tipoDestino == "Ent":
                valor = self.redondea(valor)
            elif self.tipoDestino == "Dec":
                valor = self.redondeaDec(valor)
            self.valGuardados[nomV] = valor

    def decVarBus(self, nomV):
        self.enc = 0
        if self.posVar(nomV) != -1:
            self.enc = 1
        if self.enc == 0:
            self.errNoDeclarada(nomV, "Error, variable " + nomV + " no declarada (linea " + str(self.linAct) + ")")

    def checaVarsConcat(self, lista):
        c = 0
        while c < len(lista):
            if lista[c] != '"' and lista[c] != '+':
                self.decVarBus(lista[c])
            c = c + 1

    def tipoTok(self, token):
        # tipo de lo q venga: variable o numero. Si el token esta mal escrito eso ya lo marco el lexico
        self.pos2 = self.posVar(token)
        if self.pos2 != -1:
            return self.tipoVar[self.pos2]
        if len(token) > 1 and token[0] == '-':
            token = token[1:]
        if len(token) > 0 and token[0] in self.sinLex.num:
            if '.' in token:
                return "Dec"
            return "Ent"
        if self.soloLetras(token) == 1:
            self.errNoDeclarada(token, token + " no fue declarada y se uso en linea " + str(self.linAct))
        return "error"

    def esCero(self, token):
        if len(token) == 0:
            return 0
        c = 0
        if len(token) > 1 and token[0] == '-':
            c = 1
        while c < len(token):
            if token[c] != '0' and token[c] != '.':
                return 0
            c = c + 1
        return 1

    def revisaAsig(self, nomV, tipoDest, der):
        if len(der) == 0:
            self.errSeman.append(nomV + " se quedo sin valor asignado, linea " + str(self.linAct))
            return

        if '"' in der:
            if tipoDest != "Sen" and tipoDest != "Sim":
                self.errSeman.append("no se puede meter una cadena en " + nomV + " (" + tipoDest + "), linea " + str(self.linAct))
            elif tipoDest == "Sim":
                # Sim es de un solo caracter, los espacios de las orillas no cuentan
                if len(der) == 2:
                    texto = self.textoCadena(self.inicio).strip()
                    if len(texto) != 1:
                        self.errSeman.append(nomV + " es Sim y solo guarda un caracter, se le quiso poner \"" + texto + "\", linea " + str(self.linAct))
                else:
                    self.errSeman.append(nomV + " es Sim y solo guarda un caracter, no se le puede poner una concatenacion, linea " + str(self.linAct))
            self.checaVarsConcat(der)
            return

        if der[0] == "True" or der[0] == "False":
            if tipoDest != "Ban":
                self.errSeman.append("no se puede meter un booleano en " + nomV + " (" + tipoDest + "), linea " + str(self.linAct))
            return

        if len(der) == 1:
            self.tipoVal = self.tipoTok(der[0])
            if self.tipoVal != "error":
                self.comparaTipo(nomV, tipoDest, self.tipoVal)
            return

        # ya es operacion, voy alternando: operando, operador, operando...
        self.tipoAcum = ""
        self.esperaOperando = 1
        self.opAnt = ""
        c = 0
        while c < len(der):
            tk = der[c]
            if self.esperaOperando == 0:
                if self.esOper(tk) == 0:
                    self.errSeman.append("faltó operador antes de " + tk + ", linea " + str(self.linAct))
                    return
                self.opAnt = tk
                self.esperaOperando = 1
            else:
                if self.opAnt == "/" and self.esCero(tk) == 1:
                    self.errSeman.append("division entre cero en la asignacion de " + nomV + ", linea " + str(self.linAct))
                    return
                if self.opAnt == "/" and tk in self.valGuardados and self.valGuardados[tk] == 0:
                    self.errSeman.append("division entre " + tk + " que vale 0, en la asignacion de " + nomV + ", linea " + str(self.linAct))
                    return
                self.tipoOp = self.tipoTok(tk)
                if self.tipoOp == "error":
                    return
                if self.tipoOp == "Sen" or self.tipoOp == "Ban" or self.tipoOp == "Sim":
                    self.errSeman.append(tk + " es " + self.tipoOp + ", no se puede operar, linea " + str(self.linAct))
                    return
                if self.tipoAcum == "" or self.tipoOp == "Dec":
                    self.tipoAcum = self.tipoOp
                self.esperaOperando = 0
            c = c + 1

        if self.esperaOperando == 1:
            self.errSeman.append("operacion incompleta en linea " + str(self.linAct))
            return

        self.comparaTipo(nomV, tipoDest, self.tipoAcum)

    def comparaTipo(self, nomV, tipoDest, tipoVal):
        if tipoDest == tipoVal:
            return
        if tipoDest == "Ent" and tipoVal == "Dec":
            self.errSeman.append(nomV + " es Ent y se le esta poniendo un decimal, se pierde info (linea " + str(self.linAct) + ")")
            return
        if tipoDest == "Dec" and tipoVal == "Ent":
            return  # Revisar que si mostar con .00 si es enteri
        self.errSeman.append("tipos no compatibles: " + nomV + " es " + tipoDest + " y se le quiso poner " + tipoVal + ", linea " + str(self.linAct))

    # ---------------- arboles ----------------

    def arbolSeman(self):
        self.arboles = []
        self.valGuardados = {}
        self.valCad = {} # valores de las cadenas, pa q se arrastren en concat
        self.ind = 0
        self.long = len(self.tokComp)
        while self.ind < self.long:
            tokAct = self.tokComp[self.ind]
            if self.esTipo(tokAct) == 1:
                # declaraciones no llevan arbol
                self.hastaPuntoComa()
                self.ind = self.ind + 1
            elif tokAct == "Entrada":
                self.arbolEntrada()
            elif tokAct == "Salida":
                self.arbolSalida()
            elif self.posVar(tokAct) != -1:
                self.arbolAsig(tokAct)
            else:
                self.ind = self.ind + 1
        return self.arboles

    def arbolEntrada(self):
        # el valor se pide al correr, ya no se sabe cuanto vale
        if self.ind + 1 < self.long:
            nomEnt = self.tokComp[self.ind + 1]
            if nomEnt in self.valGuardados:
                self.valGuardados.pop(nomEnt)
            if nomEnt in self.valCad:
                self.valCad.pop(nomEnt)
        self.hastaPuntoComa()
        self.ind = self.ind + 1

    def arbolSalida(self):
        # solo se grafica si es concatenacion: Salida = "a" + x + "b" ;
        self.ind = self.ind + 1
        if self.ind < self.long and self.tokComp[self.ind] == "=":
            self.ind = self.ind + 1
        inicio = self.ind
        self.hastaPuntoComa()
        der = self.tokComp[inicio:self.ind]
        if '"' in der and '+' in der:
            nodoConcat = self.armaConcat(der, inicio)
            self.arboles.append({"top": "salida", "left": "valor", "right": nodoConcat["right"],
                                 "hijos": [{"top": "Salida"}, {"top": "="}, nodoConcat]})
        self.ind = self.ind + 1

    def arbolAsig(self, nomVar):
        self.ind = self.ind + 1
        if self.ind < self.long and self.tokComp[self.ind] == "=":
            self.ind = self.ind + 1
        inicio = self.ind
        self.hastaPuntoComa()
        der = self.tokComp[inicio:self.ind]
        self.ind = self.ind + 1

        nodoVar = {"top": "nomVar", "left": "valor", "right": nomVar, "hijos": [{"top": nomVar}]}
        nodoIgual = {"top": "="}

        if len(der) == 0:
            return
        if len(der) == 2 and der[0] == '"' and der[1] == '"':
            # cadena sola: nombre = " Fernanda " , no se grafica solo se guarda
            self.valCad[nomVar] = self.textoCadena(inicio)
            return
        if '"' in der and '+' in der:
            nodoConcat = self.armaConcat(der, inicio)
            self.arboles.append({"top": "datoValor", "left": "valor", "right": nodoConcat["right"],
                                 "hijos": [nodoVar, nodoIgual, nodoConcat]})
            self.valCad[nomVar] = nodoConcat["valCad"] # ya junto, sin los +
            return
        if '"' in der or der[0] == "True" or der[0] == "False":
            return

        # operacion aritmetica
        tipoVarDestino = "Ent"
        if self.posVar(nomVar) != -1:
            tipoVarDestino = self.tipoVar[self.posVar(nomVar)]
        self.tipoDestino = tipoVarDestino
        nodoExpr = self.armaExpr(der)

        valFinal = nodoExpr["valNum"]
        if valFinal != None and tipoVarDestino == "Ent":
            valFinal = self.redondea(valFinal)  # redondear solo al asginar auna var entera
        elif valFinal != None and tipoVarDestino == "Dec":
            valFinal = self.redondeaDec(valFinal)

        # solo grafico si hay operador, z = 21 no
        hayOper = 0
        c = 0
        while c < len(der):
            if self.esOper(der[c]) == 1:
                hayOper = 1
            c = c + 1
        if hayOper == 1:
            if valFinal != None:
                textoFinal = self.formatoNum(valFinal)
            else:
                textoFinal = nodoExpr["right"]
            self.arboles.append({"top": "operacion", "left": "valor", "right": textoFinal,
                                 "hijos": [nodoVar, nodoIgual, nodoExpr]})

        if valFinal != None:
            self.valGuardados[nomVar] = valFinal

    def armaExpr(self, der):
        # como en intermedio: primero una lista operando, operador, operando...
        # luego junto * y / , despues + y - , de izq a der
        self.expr = []
        k = 0
        while k < len(der):
            if len(self.expr) % 2 == 0:
                self.expr.append(self.armaOperando(der[k]))
            elif self.esOper(der[k]) == 1:
                self.expr.append(der[k])
            else:
                break # ya no viene operador, lo demas no entra
            k = k + 1
        if len(self.expr) % 2 == 0:
            self.expr.pop(len(self.expr)-1) # quedo un operador suelto al final

        # nivel 2, multiplicaciones y divisiones
        i = 1
        while i < len(self.expr):
            if self.expr[i] == "*" or self.expr[i] == "/":
                nodo = self.juntaTermino(self.expr[i-1], self.expr[i], self.expr[i+1])
                self.expr.pop(i+1)
                self.expr.pop(i)
                self.expr[i-1] = nodo
            else:
                i = i + 2

        # cada pedazo q quedo es un termino
        i = 0
        while i < len(self.expr):
            self.expr[i] = self.envuelve("termino", self.expr[i])
            i = i + 2

        # nivel 1, sumas y restas (ya solo quedan de esas)
        while len(self.expr) > 1:
            nodo = self.juntaExpr(self.expr[0], self.expr[1], self.expr[2])
            self.expr.pop(2)
            self.expr.pop(1)
            self.expr[0] = nodo

        return self.envuelve("expr", self.expr[0])

    def envuelve(self, top, nodo):
        # el nodo de arriba nomas copia lo de su hijo
        return {"top": top, "left": "valor", "right": nodo["right"],
                "valNum": nodo["valNum"], "tipoDat": nodo["tipoDat"], "hijos": [nodo]}

    def juntaTermino(self, izq, operador, der):
        valRes = None
        if izq["valNum"] != None and der["valNum"] != None:
            if operador == "*":
                valRes = izq["valNum"] * der["valNum"]
            elif der["valNum"] != 0:
                valRes = izq["valNum"] / der["valNum"]  # si va a un Ent se redondea aqui mismo, no hasta el final
                if self.tipoDestino == "Ent":
                    valRes = self.redondea(valRes)
            if valRes != None and self.tipoDestino == "Dec":
                valRes = self.redondeaDec(valRes)
        if valRes != None:
            textoRes = self.formatoNum(valRes)
        else:
            textoRes = str(izq["right"]) + operador + str(der["right"])
        return {"top": "termino", "left": "valor", "right": textoRes,
                "valNum": valRes, "tipoDat": self.combinaTipo(izq["tipoDat"], der["tipoDat"]),
                "hijos": [izq, {"top": operador}, der]}

    def juntaExpr(self, izq, operador, der):
        valRes = None
        if izq["valNum"] != None and der["valNum"] != None:
            if operador == "+":
                valRes = izq["valNum"] + der["valNum"]
            else:
                valRes = izq["valNum"] - der["valNum"]
            if self.tipoDestino == "Dec":
                valRes = self.redondeaDec(valRes)
            textoRes = self.formatoNum(valRes)
        else:
            textoRes = str(izq["right"]) + operador + str(der["right"])
        return {"top": "expr", "left": "valor", "right": textoRes,
                "valNum": valRes, "tipoDat": self.combinaTipo(izq["tipoDat"], der["tipoDat"]),
                "hijos": [izq, {"top": operador}, der]}

    def armaOperando(self, tokAct):
        return self.envuelve("operando", self.armaHoja(tokAct))

    def armaHoja(self, tokAct):
        esNumero = 1
        tienePunto = 0
        if len(tokAct) == 0:
            esNumero = 0
        c = 0
        if len(tokAct) > 1 and tokAct[0] == '-':
            c = 1
        while c < len(tokAct):
            if tokAct[c] == '.':
                tienePunto = tienePunto + 1
            elif tokAct[c] not in self.sinLex.num:
                esNumero = 0
            c = c + 1
        if tienePunto > 1 or tokAct == '.':
            esNumero = 0 # tipo 3.4.5 , si no truena el float

        if esNumero == 1:
            if tienePunto == 1:
                valorNum = float(tokAct)
                tipoDat = "Dec"
            else:
                valorNum = int(tokAct)
                tipoDat = "Ent"
            return {"top": "numero", "left": "valor", "right": tokAct,
                    "valNum": valorNum, "tipoDat": tipoDat, "hijos": [{"top": tokAct}]}

        # si no es numero entonces es una variable
        tipoDat = "Ent"
        if self.posVar(tokAct) != -1:
            tipoDat = self.tipoVar[self.posVar(tokAct)]
        valorNum = None
        textoNodo = tokAct
        if tokAct in self.valGuardados:
            valorNum = self.valGuardados[tokAct]
            textoNodo = self.formatoNum(valorNum)
        return {"top": "nomVar", "left": "valor", "right": textoNodo,
                "valNum": valorNum, "tipoDat": tipoDat, "hijos": [{"top": tokAct}]}

    def combinaTipo(self, tipoIzq, tipoDer):
        if tipoIzq == "Dec" or tipoDer == "Dec":
            return "Dec"
        return "Ent"

    def formatoNum(self, valor):
        entero = int(valor)
        if entero == valor:
            return str(entero)
        return str(valor)

    def redondea(self, valor):
        if valor < 0:
            return -int(-valor + 0.5)
        return int(valor + 0.5)

    def redondeaDec(self, valor):
        return self.redondea(valor * 1000) / 1000

    def textoCadena(self, idxTok):
        # saca lo de adentro de la cadena q abre en tokComp[idxTok]
        # cuento cuantas comillas hay antes en la misma linea pa saber cual cadena es
        lin = self.linComp[idxTok]
        comillas = 0
        c = 0
        while c < idxTok:
            if self.tokComp[c] == '"' and self.linComp[c] == lin:
                comillas = comillas + 1
            c = c + 1
        textos = re.findall(r'"([^"]*)"', self.sinLex.lineas[lin - 1])
        if comillas // 2 < len(textos):
            return textos[comillas // 2]
        return ""

    def armaConcat(self, der, inicio):
        # separo der en elementos: cadena o variable, los + no
        elems = []
        i = 0
        while i < len(der):
            tk = der[i]
            if tk == '"':
                elems.append({"top": "cadena", "left": "valor", "right": self.textoCadena(inicio + i),
                              "hijos": [{"top": '"'}, {"top": '"'}]})
                i = i + 2
            elif tk == "+":
                i = i + 1
            else:
                # si ya se sabe lo q vale la variable pongo su valor, si no su nombre
                valor = tk
                if tk in self.valCad:
                    valor = self.valCad[tk]
                elif tk in self.valGuardados:
                    valor = self.formatoNum(self.valGuardados[tk])
                elems.append({"top": "nomVar", "left": "valor", "right": valor,
                              "hijos": [{"top": tk}]})
                i = i + 1

        if len(elems) == 0:
            return {"top": "concat", "left": "valor", "right": "", "valCad": "", "hijos": []}

        # segun la gramatica de concat
        if len(elems) == 1:
            hijos = [elems[0]]
        elif elems[0]["top"] == "cadena":
            # concat -> cadena + masCat
            hijos = [elems[0], {"top": "+"}, self.armaMasCat(elems[1:])]
        elif elems[1]["top"] == "cadena" and len(elems) == 2:
            # concat -> nomVar + cadena
            hijos = [elems[0], {"top": "+"}, elems[1]]
        elif elems[1]["top"] == "cadena":
            # concat -> nomVar + cadena + masCat
            hijos = [elems[0], {"top": "+"}, elems[1], {"top": "+"}, self.armaMasCat(elems[2:])]
        else:
            hijos = [elems[0], {"top": "+"}, self.armaMasCat(elems[1:])]

        textoRes = ""
        valJunto = "" # lo mismo pero pegado, pa guardarlo
        c = 0
        while c < len(elems):
            if c > 0:
                textoRes = textoRes + "+"
            textoRes = textoRes + elems[c]["right"]
            valJunto = valJunto + elems[c]["right"]
            c = c + 1

        return {"top": "concat", "left": "valor", "right": textoRes, "valCad": valJunto, "hijos": hijos}

    def armaMasCat(self, lista):
        # masCat -> elemCad | elemCad + masCat
        # lo armo de atras pa delante, el ultimo es el masCat mas chiquito
        k = len(lista) - 1
        elem = {"top": "elemCad", "left": "valor", "right": lista[k]["right"], "hijos": [lista[k]]}
        sig = {"top": "masCat", "left": "valor", "right": elem["right"], "hijos": [elem]}
        k = k - 1
        while k >= 0:
            elem = {"top": "elemCad", "left": "valor", "right": lista[k]["right"], "hijos": [lista[k]]}
            sig = {"top": "masCat", "left": "valor", "right": elem["right"] + "+" + sig["right"],
                   "hijos": [elem, {"top": "+"}, sig]}
            k = k - 1
        return sig

class Intermedio: # codigo intermedio, ocupa las tablas del lexico igual q semantico
    def __init__(self, sinLex):
        self.lex = sinLex
        self.nivelDos = ["*", "/"]
        self.nivelUno = ["+", "-"]
        self.asigna = []
        self.reinicia()

    def reinicia(self):
        self.tabCuadruplos = [[], [], [], []]
        self.tabTriplos = [[], [], [], []]
        self.tabPcode = [[]]
        self.tabPolaca = [[], [], []]

    def sacaIntermedio(self):
        self.reinicia()
        self.juntaAsignaciones()
        n = 0
        while n < len(self.asigna):
            nombre = self.asigna[n][1]
            der = self.asigna[n][2]
            self.rayas()
            self.porNiveles(der)
            self.llenaCuadruplos(nombre)
            self.llenaTriplos(nombre)
            self.notacionPolaca(nombre, der)
            self.llenaPcode()
            n = n + 1

    def juntaAsignaciones(self):
       # Buscar las variables gracias eñ punto ycoma
        toks = self.lex.tokComp
        lins = self.lex.linComp
        self.asigna = []
        k = 0
        while k < len(toks):
            if toks[k] in self.lex.varTipo and k + 1 < len(toks) and toks[k + 1] == "=":
                fin = k + 2
                while fin < len(toks) and toks[fin] != ";":
                    fin = fin + 1
                der = toks[k + 2:fin]
                if self.llevaCuenta(der) == 1:
                    self.asigna.append([lins[k], toks[k], der])
                k = fin
            k = k + 1
        return self.asigna

    def llevaCuenta(self, der):
        # solo las q llevan operador, cadenas y True/False no
        hay = 0
        c = 0
        while c < len(der):
            if der[c] == '"' or der[c] == "True" or der[c] == "False":
                return 0
            if self.esSigno(der[c]) == 1:
                hay = 1
            c = c + 1
        return hay

    def esSigno(self, tk):
        if tk in self.nivelDos or tk in self.nivelUno:
            return 1
        return 0

    def jerarquia(self, op):
        if op in self.nivelDos:
            return 2
        if op in self.nivelUno:
            return 1
        return 0

    def rayas(self):
        # raya entre expresion y expresion
        tablas = [self.tabCuadruplos, self.tabTriplos, self.tabPcode, self.tabPolaca]
        t = 0
        while t < len(tablas):
            c = 0
            while c < len(tablas[t]):
                tablas[t][c].append("---")
                c = c + 1
            t = t + 1

    def buscaNivel(self, nivel):
        i = 0
        while i < len(self.resto):
            if self.esSigno(self.resto[i]) == 1 and self.jerarquia(self.resto[i]) == nivel:
                return i
            i = i + 1
        return -1

    def porNiveles(self, der):
        self.resto = []
        c = 0
        while c < len(der):
            self.resto.append(der[c])
            c = c + 1
        self.pasos = []
        nivel = 2
        while nivel > 0:
            i = self.buscaNivel(nivel)
            while i != -1:
                izq = self.resto[i - 1]
                op = self.resto[i]
                derecho = self.resto[i + 1]
                self.resto.pop(i + 1)
                self.resto.pop(i)
                self.resto[i - 1] = "v" + str(len(self.pasos))
                self.pasos.append([op, izq, derecho])
                i = self.buscaNivel(nivel)
            nivel = nivel - 1
        self.ultimo = self.resto[0]

    def llenaCuadruplos(self, nombre):
        c = 0
        while c < len(self.pasos):
            self.tabCuadruplos[0].append(self.pasos[c][0])
            self.tabCuadruplos[1].append(self.pasos[c][1])
            self.tabCuadruplos[2].append(self.pasos[c][2])
            self.tabCuadruplos[3].append("v" + str(c))
            c = c + 1
        self.tabCuadruplos[0].append("=")
        self.tabCuadruplos[1].append(self.ultimo)
        self.tabCuadruplos[2].append("")
        self.tabCuadruplos[3].append(nombre)

    def llenaTriplos(self, nombre):
        c = 0
        while c < len(self.pasos):
            self.tabTriplos[0].append("[" + str(c) + "]")
            self.tabTriplos[1].append(self.pasos[c][0])
            self.tabTriplos[2].append(self.direccion(self.pasos[c][1]))
            self.tabTriplos[3].append(self.direccion(self.pasos[c][2]))
            c = c + 1
        self.tabTriplos[0].append("[" + str(c) + "]")
        self.tabTriplos[1].append("=")
        self.tabTriplos[2].append(self.direccion(self.ultimo))
        self.tabTriplos[3].append(nombre)

    def direccion(self, tk):
        # v0 se cambia por [0]
        if len(tk) > 1 and tk[0] == "v" and tk[1] in self.lex.num:
            return "[" + tk[1:] + "]"
        return tk

    def notacionPolaca(self, nombre, der):
        self.pila = [[nombre, nombre]]
        self.espera = ["="]
        self.cadena = ""
        c = 0
        while c < len(der):
            tk = der[c]
            if self.esSigno(tk) == 1:
                while self.jerarquia(self.espera[len(self.espera) - 1]) >= self.jerarquia(tk):
                    self.sacaSigno()
                self.espera.append(tk)
            else:
                self.pila.append([tk, tk])
            c = c + 1
        while len(self.espera) > 0:
            self.sacaSigno()
        self.postfija = self.pila[0][1]

    def sacaSigno(self):
        marcas = []
        c = 0
        while c < len(self.pila):
            marcas.append(self.pila[c][0])
            c = c + 1
        self.tabPolaca[0].append(self.sinMarcas(marcas))
        self.tabPolaca[1].append(self.sinMarcas(self.espera))
        op = self.espera.pop(len(self.espera) - 1)
        arriba = self.pila.pop(len(self.pila) - 1)
        abajo = self.pila.pop(len(self.pila) - 1)
        if arriba[0] != "#":
            self.cadena = self.cadena + arriba[0] + " "
        if abajo[0] != "#":
            self.cadena = self.cadena + abajo[0] + " "
        self.cadena = self.cadena + op + " "
        self.pila.append(["#", abajo[1] + " " + arriba[1] + " " + op])
        self.tabPolaca[2].append(self.cadena.strip())

    def sinMarcas(self, lista):
        texto = ""
        c = 0
        while c < len(lista):
            if lista[c] != "#":
                if texto == "":
                    texto = lista[c]
                else:
                    texto = texto + " " + lista[c]
            c = c + 1
        return texto

    def llenaPcode(self):
        partes = self.postfija.split(" ")
        self.tabPcode[0].append("lda " + partes[0] + ";")
        c = 1
        while c < len(partes):
            tk = partes[c]
            if tk == "=":
                self.tabPcode[0].append("sto;")
            elif tk == "+":
                self.tabPcode[0].append("adi;")
            elif tk == "-":
                self.tabPcode[0].append("sbi;")
            elif tk == "*":
                self.tabPcode[0].append("mpi;")
            elif tk == "/":
                self.tabPcode[0].append("div;")
            elif tk[0] in self.lex.num or (tk[0] == "-" and len(tk) > 1):
                self.tabPcode[0].append("ldc " + tk + ";")
            else:
                self.tabPcode[0].append("lod " + tk + ";")
            c = c + 1


class Optimizacion: # Optimizacion, se hace sobre las asignaciones del programa (ocupa lo del lexico)
    def __init__(self, sinLex):
        self.sinLex = sinLex
        self.lineas = sinLex.lineas
        self.tokComp = sinLex.tokComp
        self.linComp = sinLex.linComp
        self.varTipo = sinLex.varTipo
        self.tipoVar = sinLex.tipoVar
        self.vueltas = 1000 # la 2da vuelta es x si una optimizacion deja algo pa otra
        self.maxPotencia = 100 # x * 6 ya son muchas sumas, ya no conviene
        self.sentLin=[]
        self.sentTok=[]
        self.sentBorrada=[]
        self.copiaUsada=[]
        # lo de la tabla de cambios
        self.regVuelta=[]
        self.regLinea=[]
        self.regOpt=[]
        self.regAntes=[]
        self.regDespues=[]
        self.regCodigo=[] # el codigo como iba en cada cambio (pa la interfaz)
        self.regLinCod=[]
        self.codOri=[]
        self.codOpt=[]

    def optimiza(self):
        self.armaSentencias()
        self.vuelta = 1
        while self.vuelta <= self.vueltas:
            antes = len(self.regOpt)
            self.precalculoExprecionesConst()
            self.eliminacionSecNulas()
            self.reduccionPotencia()
            self.propagacionCopias()
            if len(self.regOpt) == antes:
                break # por si las moscas
            self.vuelta += 1
        self.armaCodigo()
        return self.codOpt

    def precalculoExprecionesConst(self):
        # operaciones entre puros numeros se hacen de una vez, con la jerarquia
        self.ind = 0
        while self.ind < len(self.sentTok):
            if self.esAsigArit(self.ind) == 1:
                self.antes = self.textoSent(self.ind)
                self.der = self.sacaDer(self.ind)
                self.cambio = 0
                puroNum = 1
                c = 0
                while c < len(self.der):
                    if self.esNumero(self.der[c]) == 0:
                        puroNum = 0
                    c = c + 2
                if puroNum == 1:
                    self.precalcMul()
                    self.precalcSum()
                if self.cambio == 1:
                    # redondeo si es Ent, igual q en el arbol del semantico
                    if len(self.der) == 1 and '.' in self.der[0] and self.tipoDe(self.sentTok[self.ind][0]) == "Ent":
                        self.der[0] = str(self.redondea(float(self.der[0])))
                    self.ponDer(self.ind, self.der)
                    self.guardaCambio(self.ind, "Precalculo de expresiones constantes", self.antes)
            self.ind = self.ind + 1

    def precalcMul(self):
        # * y / , bloq es pa cuando una ya no se pudo y lo q sigue del termino depende de esa
        bloq = 0
        i = 1
        while i < len(self.der) - 1:
            if self.der[i] == "+" or self.der[i] == "-":
                bloq = 0
                i += 2
                continue
            sePuede = 0
            if bloq == 0 and self.esNumero(self.der[i-1]) == 1 and self.esNumero(self.der[i+1]) == 1:
                sePuede = 1
            if self.der[i] == "/" and self.esCero(self.der[i+1]) == 1:
                sePuede = 0
            if sePuede == 1:
                res = self.opera(self.der[i-1], self.der[i], self.der[i+1])
                va = self.valorNum(self.der[i-1])
                vb = self.valorNum(self.der[i+1])
                if self.der[i] == "*":
                    real = va * vb
                else:
                    real = va / vb
                    if self.tipoDe(self.sentTok[self.ind][0]) == "Ent":
                        real = self.redondea(real)
                        res = str(real)
                if self.tipoDe(self.sentTok[self.ind][0]) == "Dec":
                    real = self.redondeaDec(real)
                    if abs(float(res) - real) > 0.0000001:
                        res = str(real)
                if abs(float(res) - real) > 0.0000001:
                    sePuede = 0
            if sePuede == 1:
                self.der[i-1] = res
                self.der.pop(i+1)
                self.der.pop(i)
                self.cambio = 1
            else:
                bloq = 1
                i += 2

    def precalcSum(self):
        # + y - nomas desde el principio, x + 2 + 3 no se puede pq va primero x + 2
        while len(self.der) >= 3:
            if self.der[1] != "+" and self.der[1] != "-":
                return
            if self.esNumero(self.der[0]) == 0 or self.esNumero(self.der[2]) == 0:
                return
            if len(self.der) > 3 and self.der[3] != "+" and self.der[3] != "-":
                return
            res = self.opera(self.der[0], self.der[1], self.der[2])
            if self.der[1] == "+":
                real = self.valorNum(self.der[0]) + self.valorNum(self.der[2])
            else:
                real = self.valorNum(self.der[0]) - self.valorNum(self.der[2])
            if self.tipoDe(self.sentTok[self.ind][0]) == "Dec":
                real = self.redondeaDec(real)
                if abs(float(res) - real) > 0.0000001:
                    res = str(real)
            if abs(float(res) - real) > 0.0000001:
                return
            self.der[0] = res
            self.der.pop(2)
            self.der.pop(1)
            self.cambio = 1

    def eliminacionSecNulas(self):
        # x + 0, 0 + x, x - 0, x * 1, 1 * x, x / 1 (el x = x que quede lo quita propagacion)
        for n in range(len(self.sentTok)):
            if self.esAsigArit(n) == 0:
                continue
            antes = self.textoSent(n)
            der = self.sacaDer(n)
            hayVar = 0
            c = 0
            while c < len(der):
                if self.esNumero(der[c]) == 0:
                    hayVar = 1
                c = c + 2
            if hayVar == 0:
                continue
            cambio = 0
            i = 1
            while i < len(der) - 1:
                op = der[i]
                if (op == "*" or op == "/") and self.esUno(der[i+1]) == 1:
                    der.pop(i+1)
                    der.pop(i)
                    cambio = 1
                elif op == "*" and self.esUno(der[i-1]) == 1 and (i == 1 or der[i-2] == "+" or der[i-2] == "-"):
                    der.pop(i)
                    der.pop(i-1)
                    cambio = 1
                elif (op == "+" or op == "-") and self.esCero(der[i+1]) == 1 and (i+2 >= len(der) or der[i+2] == "+" or der[i+2] == "-"):
                    der.pop(i+1)
                    der.pop(i)
                    cambio = 1
                elif op == "+" and i == 1 and self.esCero(der[0]) == 1:
                    der.pop(1)
                    der.pop(0)
                    cambio = 1
                else:
                    i = i + 2
            #print(der)
            if cambio == 1:
                self.ponDer(n, der)
                self.guardaCambio(n, "Eliminacion de secuencias nulas", antes)

    def reduccionPotencia(self):
        # x * 3 -> x + x + x , el termino tiene q ser puras multiplicaciones (a * 2 * 3 -> 6 veces a)
        n = 0
        while n < len(self.sentTok):
            if self.esAsigArit(n) == 1:
                antes = self.textoSent(n)
                der = self.sacaDer(n)
                nuevo = [] # aqui se va armando como queda
                cambio = 0
                k = 0
                while k < len(der):
                    fin = k + 1
                    soloMul = 1
                    while fin < len(der) and der[fin] != "+" and der[fin] != "-":
                        if der[fin] == "/":
                            soloMul = 0
                        fin = fin + 2
                    self.base = ""
                    self.veces = 0
                    if soloMul == 1 and fin - k >= 3:
                        self.buscaBase(der[k:fin])
                    if self.base == "":
                        c = k
                        while c < fin:
                            nuevo.append(der[c])
                            c = c + 1
                    else:
                        # si venia un - antes queda a - x - x , si no a + x + x
                        signo = "+"
                        if k > 0 and der[k-1] == "-":
                            signo = "-"
                        nuevo.append(self.base)
                        c = 1
                        while c < self.veces:
                            nuevo.append(signo)
                            nuevo.append(self.base)
                            c = c + 1
                        cambio = 1
                    if fin < len(der):
                        nuevo.append(der[fin])
                    k = fin + 1
                if cambio == 1:
                    self.ponDer(n, nuevo)
                    self.guardaCambio(n, "Reduccion de potencia", antes)
            n = n + 1

    def buscaBase(self, termino):
        # la base es la variable (o el decimal), los demas son las veces. Si todos son enteros la base es el primero
        otros = []
        enteros = []
        c = 0
        while c < len(termino):
            if self.esNumero(termino[c]) == 1 and self.valorNum(termino[c]) == int(self.valorNum(termino[c])):
                enteros.append(termino[c])
            else:
                otros.append(termino[c])
            c = c + 2
        if len(otros) > 1:
            return
        if len(otros) == 1:
            base = otros[0]
        else:
            base = enteros.pop(0)
        veces = 1
        c = 0
        while c < len(enteros):
            veces = veces * int(self.valorNum(enteros[c]))
            c = c + 1
        if veces < 2 or veces > self.maxPotencia:
            return
        self.base = base
        self.veces = veces

    def propagacionCopias(self):
        # z = a ; en las de abajo z se cambia x a, hasta q z o a cambien (o los pidan con Entrada)
        # Nota pra mi: constantes no, eso no es copia
        self.copias = {}
        self.deDonde = {} # en q sentencia se hizo cada copia
        n = 0
        while n < len(self.sentTok):
            toks = self.sentTok[n]
            if self.sentBorrada[n] == 0:
                if toks[0] == "Entrada" and len(toks) > 1:
                    self.quitaCopia(toks[1])
                elif toks[0] == "Salida":
                    antes = self.textoSent(n)
                    cambio = 0
                    i = 2
                    while i < len(toks):
                        if toks[i] in self.copias:
                            self.copiaUsada.append(self.deDonde[toks[i]])
                            toks[i] = self.copias[toks[i]]
                            cambio = 1
                        i = i + 1
                    if cambio == 1:
                        self.guardaCambio(n, "Propagacion de copias", antes)
                elif self.esAsig(n) == 1:
                    nomV = toks[0]
                    der = self.sacaDer(n)
                    if len(der) == 1 and der[0] == nomV:
                        antes = self.textoSent(n)
                        self.sentBorrada[n] = 1
                        self.guardaCambio(n, "Propagacion de copias", antes)
                        n = n + 1
                        continue
                    cambio = 0
                    if self.esArit(der) == 1:
                        antes = self.textoSent(n)
                        i = 0
                        while i < len(der): # solo operandos, van en par
                            if der[i] in self.copias:
                                self.copiaUsada.append(self.deDonde[der[i]])
                                der[i] = self.copias[der[i]]
                                cambio = 1
                            i = i + 2
                        if cambio == 1:
                            self.ponDer(n, der)
                            self.guardaCambio(n, "Propagacion de copias", antes)
                    self.quitaCopia(nomV)
                    # si la copia se acaba de cambiar en esta vuelta (d = c -> d = a) se propaga hasta la otra
                    if self.esArit(der) == 1 and len(der) == 1 and der[0] != nomV and self.esNumero(der[0]) == 0 and cambio == 0 and self.tipoDe(der[0]) == self.tipoDe(nomV):
                        self.copias[nomV] = der[0]
                        self.deDonde[nomV] = n
            n = n + 1

        # la copia q ya se propago y nadie lee abajo sobra
        for n in range(len(self.sentTok)):
            if self.esCopia(n) == 1 and n in self.copiaUsada and self.seUsaDespues(n, self.sentTok[n][0]) == 0:
                antes = self.textoSent(n)
                self.sentBorrada[n] = 1
                self.guardaCambio(n, "Propagacion de copias", antes)

    def quitaCopia(self, nomV):
        # sale si es la q cambio o si otra copia valia eso
        for nom in list(self.copias):
            if nom == nomV or self.copias[nom] == nomV:
                del self.copias[nom]

    def esCopia(self, n):
        if self.esAsig(n) == 0:
            return 0
        der = self.sacaDer(n)
        if len(der) == 1 and der[0] in self.varTipo and der[0] != self.sentTok[n][0]:
            return 1
        return 0

    def seUsaDespues(self, n, nomV):
        k = n + 1
        while k < len(self.sentTok):
            toks = self.sentTok[k]
            if self.sentBorrada[k] == 1 or self.esTipo(toks[0]) == 1:
                k = k + 1
                continue
            if toks[0] == "Entrada":
                if len(toks) > 1 and toks[1] == nomV:
                    return 0 # le piden otro valor
            elif len(toks) > 1 and toks[1] == "=":
                if nomV in toks[2:]:
                    return 1
                if toks[0] == nomV:
                    return 0 # le ponen otro valor sin leerla
            elif nomV in toks:
                return 1
            k = k + 1
        return 0

    def esTipo(self, tk):
        if tk == "Ent" or tk == "Dec" or tk == "Ban" or tk == "Sim" or tk == "Sen":
            return 1
        return 0

    def armaSentencias(self):
        # el tokComp por sentencias hasta el ; , Begin End y && van solos
        # la cadena se junta en un token con su texto
        self.sentLin=[]
        self.sentTok=[]
        self.sentBorrada=[]
        self.copiaUsada=[]
        self.regVuelta=[]
        self.regLinea=[]
        self.regOpt=[]
        self.regAntes=[]
        self.regDespues=[]
        self.regCodigo=[]
        self.regLinCod=[]
        ind = 0
        largo = len(self.tokComp)
        while ind < largo:
            tk = self.tokComp[ind]
            lin = self.linComp[ind]
            if tk == "Begin" or tk == "End":
                toks = [tk]
                ind = ind + 1
            elif tk == "&&":
                linea = self.lineas[lin - 1]  # el lexico no guarda el texto del comentario
                toks = [linea[linea.find('&&'):].strip()]
                ind = ind + 1
            else:
                toks = []
                while ind < largo and self.tokComp[ind] != ";":
                    if self.tokComp[ind] == '"' and ind + 1 < largo and self.tokComp[ind+1] == '"':
                        toks.append('"' + self.textoCadena(ind) + '"')
                        ind = ind + 2
                    else:
                        toks.append(self.tokComp[ind])
                        ind = ind + 1
                if ind < largo:
                    toks.append(";")
                    ind = ind + 1
            self.sentLin.append(lin)
            self.sentTok.append(toks)
            self.sentBorrada.append(0)

    def armaCodigo(self):
        self.codOri = []
        for linea in self.lineas:
            if linea.strip() != "":
                self.codOri.append(linea.rstrip())
        self.codOpt = self.juntaCodigo(-1)

    def juntaCodigo(self, nBusca):
        # otra vez por linea, sin las borradas. linEncontrada = renglon donde quedo nBusca
        codigo = []
        self.linEncontrada = -1
        linAnt = -1
        texto = ""
        n = 0
        while n < len(self.sentTok):
            if self.sentBorrada[n] == 0:
                if self.sentLin[n] != linAnt and texto != "":
                    codigo.append(texto)
                    texto = ""
                if texto == "":
                    texto = self.textoSent(n)
                else:
                    texto = texto + " " + self.textoSent(n)
                if n == nBusca:
                    self.linEncontrada = len(codigo)
                linAnt = self.sentLin[n]
            n = n + 1
        if texto != "":
            codigo.append(texto)
        return codigo

    def esAsig(self, n):
        toks = self.sentTok[n]
        if self.sentBorrada[n] == 1 or len(toks) < 3:
            return 0
        if toks[0] in self.varTipo and toks[1] == "=":
            return 1
        return 0

    def esArit(self, der):
        # que no traiga cadenas ni True/False
        if len(der) == 0:
            return 0
        for tk in der:
            if tk[0] == '"' or tk == "True" or tk == "False":
                return 0
        return 1

    def esAsigArit(self, n):
        if self.esAsig(n) == 1 and self.esArit(self.sacaDer(n)) == 1:
            return 1
        return 0

    def sacaDer(self, n):
        # lo de despues del = sin el ; , es copia
        toks = self.sentTok[n]
        fin = len(toks)
        if toks[fin-1] == ";":
            fin = fin - 1
        return toks[2:fin]

    def ponDer(self, n, der):
        toks = self.sentTok[n]
        nuevo = [toks[0], toks[1]] + der
        if toks[len(toks)-1] == ";":
            nuevo.append(";")
        self.sentTok[n] = nuevo

    def textoSent(self, n):
        return " ".join(self.sentTok[n])

    def guardaCambio(self, n, nomOpt, antes):
        self.regVuelta.append(self.vuelta)
        self.regLinea.append(self.sentLin[n])
        self.regOpt.append(nomOpt)
        self.regAntes.append(antes)
        if self.sentBorrada[n] == 1:
            self.regDespues.append("(se elimina)")
        else:
            self.regDespues.append(self.textoSent(n))
        self.regCodigo.append(self.juntaCodigo(n))
        self.regLinCod.append(self.linEncontrada)

    def tipoDe(self, nomV):
        tipo = ""
        c = 0
        while c < len(self.varTipo):
            if self.varTipo[c] == nomV:
                tipo = self.tipoVar[c]
            c = c + 1
        return tipo

    def esNumero(self, tk):
        if len(tk) > 1 and tk[0] == '-':
            tk = tk[1:]
        if len(tk) == 0 or tk == '.':
            return 0
        puntos = 0
        for car in tk:
            if car == '.':
                puntos = puntos + 1
            elif car not in self.sinLex.num:
                return 0
        if puntos > 1:
            return 0
        return 1

    def valorNum(self, tk):
        if '.' in tk:
            return float(tk)
        return int(tk)

    def esCero(self, tk):
        if self.esNumero(tk) == 1 and self.valorNum(tk) == 0:
            return 1
        return 0

    def esUno(self, tk):
        if self.esNumero(tk) == 1 and self.valorNum(tk) == 1:
            return 1
        return 0

    def cuantasVeces(self, tk):
        # cuantas x van, 0 si no es entero de 2 a maxPotencia
        if self.esNumero(tk) == 0:
            return 0
        val = self.valorNum(tk)
        if val != int(val) or val < 2 or val > self.maxPotencia:
            return 0
        return int(val)

    def redondea(self, valor):
        if valor < 0:
            return -int(-valor + 0.5)
        return int(valor + 0.5)

    def redondeaDec(self, valor):
        return self.redondea(valor * 1000) / 1000

    def opera(self, a, oper, b):
        va = self.valorNum(a)
        vb = self.valorNum(b)
        if oper == "+":
            res = va + vb
        elif oper == "-":
            res = va - vb
        elif oper == "*":
            res = va * vb
        else:
            res = va / vb
        esDec = 0
        if '.' in a or '.' in b:
            esDec = 1
        if oper == "/" and va % vb != 0:
            esDec = 1 # division q no da exacta
        if esDec == 0:
            return str(int(res))
        return str(round(float(res), 4))

    def textoCadena(self, idxTok):
        # igual q en semantico
        lin = self.linComp[idxTok]
        comillas = 0
        c = 0
        while c < idxTok:
            if self.tokComp[c] == '"' and self.linComp[c] == lin:
                comillas = comillas + 1
            c = c + 1
        textos = re.findall(r'"([^"]*)"', self.lineas[lin - 1])
        if comillas // 2 < len(textos):
            return textos[comillas // 2]
        return ""