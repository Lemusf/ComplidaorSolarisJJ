import customtkinter as ctk
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, filedialog, messagebox
import io, os, tempfile, contextlib
from logLexSinta import SinLex, Sinta, Semantico, Intermedio, Optimizacion
import io, os, tempfile, contextlib, json 
from arbol_semantico import VisorArbolSemantico, arbol_desde_dict
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")



COLORES_MANUALES = {
    "editorFondo":     ("#FAFAFA", "#1B1B1F"),
    "editorTexto":     ("#1A202C", "#E6E6E6"),
    "editorCursor":    ("#1A56DB", "#5B8DEF"),
    "editorSeleccion": ("#CBD7F5", "#2D3F66"),
    "lienzoFondo":     ("#ECEEF2", "#202024"),
    "numeroTexto":     ("#9AA3AF", "#6B7280"),
    "tablaFondo":      ("#FFFFFF", "#242428"),
    "tablaTexto":      ("#1A202C", "#E6E6E6"),
    "tablaEncabezado": ("#EDF0F4", "#2A2A30"),
    "tablaSeleccion":  ("#3B6FE0", "#2D3F66"),
    "filaPar":         ("#F5F7FA", "#242428"),
    "filaImpar":       ("#FFFFFF", "#1E1E22"),
    "manija":          ("#C2CAD6", "#3A3A40"),
    "resaltado":       ("#FFF1B8", "#5A4A12"),
}

GRAMATICA_OPERACION = [
    ("prinFin → Begin codigo End | Begin codigo End comentario",
     "<prinFin.valor> → Begin <codigo.valor> End | Begin <codigo.valor> End <comentario.valor>",
     False),
    ("codigo → decVar codigo | datoValor codigo | pedValor codigo | operacion codigo | salida codigo | decVar | datoValor | pedValor | operacion | salida",
     "<codigo1.valor> → <decVar.valor> <codigo2.valor> | <datoValor.valor> <codigo3.valor> | <pedValor.valor> <codigo4.valor> | <operacion.valor> <codigo5.valor> | <salida.valor> <codigo6.valor> | <decVar.valor> | <datoValor.valor> | <pedValor.valor> | <operacion.valor> | <salida.valor>",
     False),
    ("decVar → tipoDato nomVar ; | tipoDato nomVar , nomVar ; | tipoDato nomVar ; decVar | tipoDato nomVar , nomVar ; decVar",
     "<decVar1.valor> → <tipoDato.valor> <nomVar.valor> <;.valor> | <tipoDato.valor> <nomVar.valor> <,.valor> <nomVar.valor> <;.valor> | <tipoDato.valor> <nomVar.valor> <;.valor> <decVar2.valor> | <tipoDato.valor> <nomVar1.valor> <,.valor> <nomVar.valor> <;.valor> <decVar3.valor>",
     False),
    ("tipoDato → Ent | Dec | Ban | Sim | Sen",
     "<tipoDato.valor> → <Ent.valor> | <Dec.valor> | <Ban.valor> | <Sim.valor> | <Sen.valor>",
     False),
    ("datoValor → nomVar = numero ; | nomVar = cadena ; | nomVar = True ; | nomVar = False ; | nomVar = concat ; (cada una con su version encadenada + datoValor)",
     "<datoValor.valor> → <nomVar.valor> <=.valor> <numero.valor> <;.valor> | <nomVar.valor> <=.valor> <cadena.valor> <;.valor> | <nomVar.valor> <=.valor> <True.valor> <;.valor> | <nomVar.valor> <=.valor> <False.valor> <;.valor> | <nomVar.valor> <=.valor> <concat.valor> <;.valor>",
     False),
    ("cadena → \" \"",
     "<cadena.valor> → <\".valor> <\".valor>",
     False),
    ("pedValor → Entrada nomVar = cadena ; | Entrada nomVar = cadena ; pedValor",
     "<pedValor1.valor> → <Entrada.valor> <nomVar.valor> <=.valor> <cadena.valor> <;.valor> | <Entrada.valor> <nomVar.valor> <=.valor> <cadena.valor> <;.valor> <pedValor2.valor>",
     False),
    ("operacion → nomVar = expr ; | nomVar = expr ; operacion",
     "<operacion1.valor> → <nomVar.valor> <=.valor> <expr.valor> <;.valor> | <nomVar.valor> <=.valor> <expr.valor> <;.valor> <operacion2.valor>",
     True),
    ("expr → termino | termino opSuma expr",
     "<expr1.valor> → <termino.valor> | <termino.valor> <opSuma.valor> <expr2.valor>",
     True),
    ("termino → operando | operando opMul termino",
     "<termino1.valor> → <operando.valor> | <operando.valor> <opMul.valor> <termino2.valor>",
     True),
    ("operando → nomVar | numero",
     "<operando.valor> → <nomVar.valor> | <numero.valor>",
     True),
    ("opSuma → + | -",
     "<opSuma.valor> → <+.valor> | <-.valor>",
     True),
    ("opMul → * | /",
     "<opMul.valor> → <*.valor> | </.valor>",
     True),
    ("nomVar → (a-z)+",
     "<nomVar.valor> → <(a-z)+.valor>",
     True),
    ("numero → (0-9)+ | (0-9)+ . (0-9)+",
     "<numero.valor> → <(0-9)+.valor> | <(0-9)+1.valor> <..valor> <(0-9)+2.valor>",
     True),
    ("salida → Salida = cadena ; | Salida = cadena , nomVar ; | Salida = concat ; (cada una con su version encadenada + salida)",
     "<salida1.valor> → <Salida2.valor> <=.valor> <cadena.valor> <;.valor> | <Salida3.valor> <=.valor> <cadena.valor> <,.valor> <nomVar.valor> <;.valor> | <Salida4.valor> <=.valor> <concat.valor> <;.valor>",
     False),
    ("concat → cadena + masCat | nomVar + cadena | nomVar + cadena + masCat",
     "<concat.valor> → <cadena.valor> <+.valor> <masCat.valor> | <nomVar.valor> <+.valor> <cadena.valor> | <nomVar.valor> <+1.valor> <cadena.valor> <+2.valor> <masCat.valor>",
     False),
    ("masCat → elemCad | elemCad + masCat",
     "<masCat1.valor> → <elemCad.valor> | <elemCad.valor> <+.valor> <masCat2.valor>",
     False),
    ("elemCad → cadena | nomVar",
     "<elemCad.valor> → <cadena.valor> | <nomVar.valor>",
     False),
    ("comentario → && | && comentario",
     "<comentario1.valor> → <&&.valor> | <&&.valor> <comentario2.valor>",
     False),
]
#Funetes para los widwgets
FUENTE_EDITOR     = ("Courier New", 13)
FUENTE_NUMEROS    = ("Courier New", 11)
FUENTE_TABLA      = ("Courier New", 11)
FUENTE_TABLA_ENC  = ("Courier New", 12, "bold")


def colorTema(clave):
    indice = 0 if ctk.get_appearance_mode() == "Light" else 1
    return COLORES_MANUALES[clave][indice]


class CompiladorInterfaz(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Compilador Solaris")
        self.geometry("1320x780")
        self.minsize(960, 620)
        

       
        self.fuenteTitulo   = ctk.CTkFont(size=20, weight="bold")
        self.fuenteSubtitulo = ctk.CTkFont(size=12)
        self.fuenteEtiqueta = ctk.CTkFont(size=13, weight="bold")
        self.fuenteBoton    = ctk.CTkFont(size=13)
        self.fuenteMono     = ctk.CTkFont(family="Courier New", size=13)
        self.fuenteMonoChica = ctk.CTkFont(family="Courier New", size=11)

       
        self.colorBotonDefecto = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        self.colorHoverDefecto = ctk.ThemeManager.theme["CTkButton"]["hover_color"]

        # de la aplicacion
        self.analizadorLexico = None
        self.codigoAnalizado = ""
        self.recorridoSintactico = ""     # texto completo del recorrido sintactico
        self.alturaErrores = 170
        self.alturaMinErrores = 90
        self.alturaMaxErrores = 600

        self.construirCabecera()
        self.construirContenedor()
        self.mostrarPaginaPrincipal()
        self.arbolesSemanticos = []
        self.indiceArbolActual = 0
        self.intermedioActual = None
        self.optimizacionActual = None

       
        self.after(120, self.dibujarNumerosLinea)

    # Cabecera

    def construirCabecera(self):
        cabecera = ctk.CTkFrame(self, height=66, corner_radius=0)
        cabecera.pack(fill="x")
        cabecera.pack_propagate(False)

        contenido = ctk.CTkFrame(cabecera, fg_color="transparent")
        contenido.pack(fill="both", expand=True, padx=18, pady=10)

        ctk.CTkLabel(contenido, text="⬢  COMPILADOR SOLARIS",
                     font=self.fuenteTitulo).pack(side="left")
        ctk.CTkLabel(contenido, text="v1.0  ·  Léxico, sintáctico, semántico, intermedio y optimización",
                     font=self.fuenteSubtitulo,
                     text_color=("gray35", "gray60")).pack(side="left", padx=14)

        self.etiquetaEstado = ctk.CTkLabel(contenido, text="●  listo",
                                           font=self.fuenteEtiqueta,
                                           text_color="#0E9F6E")
        self.etiquetaEstado.pack(side="right", padx=(12, 4))

        self.interruptorTema = ctk.CTkSwitch(contenido, text="Modo oscuro",
                                             command=self.cambiarTema)
        self.interruptorTema.pack(side="right", padx=12)

    def establecerEstado(self, texto, color=None):
        self.etiquetaEstado.configure(text=f"●  {texto}",
                                      text_color=color or "#0E9F6E")

    # Contender y paginas apliadas

    def construirContenedor(self):
        self.contenedorPrincipal = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedorPrincipal.pack(fill="both", expand=True)
        self.contenedorPrincipal.rowconfigure(0, weight=1)
        self.contenedorPrincipal.columnconfigure(0, weight=1)

      
        self.paginaPrincipal = ctk.CTkFrame(self.contenedorPrincipal,
                                            fg_color="transparent")
        self.paginaTablas = ctk.CTkFrame(self.contenedorPrincipal,
                                         fg_color="transparent")
        self.paginaPrincipal.grid(row=0, column=0, sticky="nsew")
        self.paginaTablas.grid(row=0, column=0, sticky="nsew")

        self.construirPaginaPrincipal()
        self.construirPaginaResultados()

    def mostrarPaginaPrincipal(self):
        self.paginaPrincipal.tkraise()
        self.establecerEstado("editor", "#1A56DB")

    def mostrarPaginaResultados(self):
        if self.analizadorLexico is None:
            messagebox.showinfo(
                "Sin análisis",
                "Ejecuta primero el análisis Léxico para generar las tablas.")
            return
        self.poblarTablas()
        self.mostrarVistaLexico()          # vista por defecto al entrar
        self.paginaTablas.tkraise()
        self.establecerEstado("resultados", "#0E9F6E")

 

    def construirPaginaPrincipal(self):
        pagina = self.paginaPrincipal
        pagina.columnconfigure(0, weight=3)   # editor
        pagina.columnconfigure(1, weight=2)   # analisis
        pagina.rowconfigure(0, weight=1)       # contenido (crece)
        pagina.rowconfigure(1, weight=0)       # manija de arrastre
        pagina.rowconfigure(2, weight=0)       # panel de errores

        self.construirPanelEditor(pagina)
        self.construirPanelAnalisis(pagina)
        self.construirManijaRedimension(pagina)
        self.construirPanelErrores(pagina)

    # panel del editor 
    def construirPanelEditor(self, contenedorPadre):
        marcoEditor = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marcoEditor.grid(row=0, column=0, sticky="nsew",
                         padx=(12, 6), pady=(12, 6))
        marcoEditor.rowconfigure(1, weight=1)
        marcoEditor.columnconfigure(0, weight=1)

        ctk.CTkLabel(marcoEditor, text="Editor de código",
                     font=self.fuenteEtiqueta, anchor="w").grid(
                         row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        # zona del editor: numeracion + texto + barras
        zonaEditor = ctk.CTkFrame(marcoEditor, fg_color="transparent")
        zonaEditor.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 6))
        zonaEditor.rowconfigure(0, weight=1)
        zonaEditor.columnconfigure(1, weight=1)

        self.lienzoNumeros = tk.Canvas(zonaEditor, width=44, highlightthickness=0,
                                       bd=0, bg=colorTema("lienzoFondo"))
        self.lienzoNumeros.grid(row=0, column=0, sticky="ns")

        self.editorCodigo = tk.Text(
            zonaEditor, wrap="none", relief="flat", bd=0, padx=8, pady=6,
            font=FUENTE_EDITOR,
            bg=colorTema("editorFondo"), fg=colorTema("editorTexto"),
            insertbackground=colorTema("editorCursor"),
            selectbackground=colorTema("editorSeleccion"))
        self.editorCodigo.grid(row=0, column=1, sticky="nsew")

        self.barraVerticalEditor = ctk.CTkScrollbar(
            zonaEditor, command=self.desplazarEditor)
        self.barraVerticalEditor.grid(row=0, column=2, sticky="ns")
        barraHorizontal = ctk.CTkScrollbar(
            zonaEditor, orientation="horizontal", command=self.editorCodigo.xview)
        barraHorizontal.grid(row=1, column=1, sticky="ew")

        self.editorCodigo.configure(yscrollcommand=self.alDesplazarEditor,
                                    xscrollcommand=barraHorizontal.set)
        self.editorCodigo.bind("<KeyRelease>", self.dibujarNumerosLinea)
        self.editorCodigo.bind("<Configure>", self.dibujarNumerosLinea)

        ctk.CTkButton(marcoEditor, text="Cargar archivo", width=150,
                      font=self.fuenteBoton, command=self.cargarArchivo).grid(
                          row=2, column=0, sticky="w", padx=14, pady=(4, 12))

    def alDesplazarEditor(self, primero, ultimo):
        """yscrollcommand del editor: mueve la barra y repinta los numeros."""
        self.barraVerticalEditor.set(primero, ultimo)
        self.dibujarNumerosLinea()

    def desplazarEditor(self, *argumentos):
        """command de la barra: desplaza el texto y repinta los numeros."""
        self.editorCodigo.yview(*argumentos)
        self.dibujarNumerosLinea()

    def dibujarNumerosLinea(self, evento=None):
        self.lienzoNumeros.delete("all")
        indice = self.editorCodigo.index("@0,0")
        while True:
            informacionLinea = self.editorCodigo.dlineinfo(indice)
            if informacionLinea is None:
                break
            posicionY = informacionLinea[1]
            numero = int(str(indice).split(".")[0])
            self.lienzoNumeros.create_text(
                36, posicionY, anchor="ne", text=str(numero),
                font=FUENTE_NUMEROS, fill=colorTema("numeroTexto"))
            indice = self.editorCodigo.index(f"{indice}+1line")
            if self.editorCodigo.compare(indice, ">=", "end"):
                break

    # panel de analisis 
    def construirPanelAnalisis(self, contenedorPadre):
        marcoAnalisis = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marcoAnalisis.grid(row=0, column=1, sticky="nsew",
                           padx=(6, 12), pady=(12, 6))
        marcoAnalisis.columnconfigure(0, weight=1)
        marcoAnalisis.columnconfigure(1, weight=1)

        ctk.CTkLabel(marcoAnalisis, text="Análisis", font=self.fuenteEtiqueta,
                     anchor="w").grid(row=0, column=0, columnspan=2,
                                      sticky="ew", padx=14, pady=(12, 8))

        # Cada tupla: (texto, activo, accion)
        self.botonesFases = {} 
        fases = [
            ("Léxico",            True,  self.analizarLexico),
            ("Sintáctico",        False, self.analizarSintactico),
            ("Semántico",         False, self.analizarSemantico),
            ("Código intermedio", False, None),
            ("Optimización",      False, self.analizarOptimizacion),
            ("Código objeto",     False, None),
        ]
        fila = 1
        for nombre, activo, accion in fases:
            boton = ctk.CTkButton(
                marcoAnalisis, text=nombre, height=34, font=self.fuenteBoton,
                state="normal" if activo else "disabled",
                command=accion if accion else (lambda: None))
            boton.grid(row=fila, column=0, columnspan=2,
                       sticky="ew", padx=14, pady=4)
            self.botonesFases[nombre] = boton  
            fila += 1

        separador = ctk.CTkFrame(marcoAnalisis, height=2,
                                 fg_color=("#D0D5DD", "#3A3A40"))
        separador.grid(row=fila, column=0, columnspan=2,
                       sticky="ew", padx=14, pady=8)
        fila += 1

        self.botonTablas = ctk.CTkButton(
            marcoAnalisis, text="Mostrar tablas", height=34,
            font=self.fuenteBoton, fg_color="#0E9F6E", hover_color="#0B7E58",
            command=self.mostrarPaginaResultados)
        self.botonTablas.grid(row=fila, column=0, sticky="ew",
                              padx=(14, 6), pady=4)
        botonLimpiar = ctk.CTkButton(
            marcoAnalisis, text="Limpiar", height=34, font=self.fuenteBoton,
            fg_color="#C53030", hover_color="#9B2C2C", command=self.limpiar)
        botonLimpiar.grid(row=fila, column=1, sticky="ew", padx=(6, 14), pady=4)
        fila += 1

        

        ctk.CTkLabel(marcoAnalisis, text="Información del compilador",
                     font=self.fuenteSubtitulo, anchor="w",
                     text_color=("gray40", "gray60")).grid(
                         row=fila, column=0, columnspan=2, sticky="ew",
                         padx=14, pady=(10, 4))
        fila += 1

        self.textoInformacion = ctk.CTkTextbox(
            marcoAnalisis, font=self.fuenteMonoChica, wrap="word",
            activate_scrollbars=True)
        self.textoInformacion.grid(row=fila, column=0, columnspan=2,
                                   sticky="nsew", padx=12, pady=(0, 12))
        marcoAnalisis.rowconfigure(fila, weight=1)
        self.poblarInformacion()

    # manija de arrastre 
    def construirManijaRedimension(self, contenedorPadre):
        self.manijaErrores = ctk.CTkFrame(
            contenedorPadre, height=12, corner_radius=6,
            fg_color=colorTema("manija"))
        self.manijaErrores.grid(row=1, column=0, columnspan=2,
                                sticky="ew", padx=12, pady=2)
        self.manijaErrores.grid_propagate(False)

        self.indicadorManija = ctk.CTkLabel(
            self.manijaErrores, text="⠿⠿⠿", height=10,
            text_color=("gray35", "gray65"))
        self.indicadorManija.place(relx=0.5, rely=0.5, anchor="center")

        # El arrastre funciona tanto sobre la barra como sobre su indicador
        for objetivo in (self.manijaErrores, self.indicadorManija):
            objetivo.configure(cursor="sb_v_double_arrow")
            objetivo.bind("<Button-1>", self.iniciarRedimension)
            objetivo.bind("<B1-Motion>", self.redimensionarErrores)

    def iniciarRedimension(self, evento):
        self.yArrastreInicial = evento.y_root
        self.alturaArrastreInicial = self.alturaErrores
        # se limita el maximo para no tapar por completo el editor
        altoPagina = self.paginaPrincipal.winfo_height()
        self.alturaMaxErrores = max(self.alturaMinErrores, altoPagina - 240)

    def redimensionarErrores(self, evento):
        # arrastrar hacia arriba -> el panel crece
        desplazamiento = self.yArrastreInicial - evento.y_root
        nuevaAltura = self.alturaArrastreInicial + desplazamiento
        nuevaAltura = max(self.alturaMinErrores,
                          min(nuevaAltura, self.alturaMaxErrores))
        self.alturaErrores = nuevaAltura
        self.marcoErrores.configure(height=nuevaAltura)

    # panel de errores  (SOLO errores)
    def construirPanelErrores(self, contenedorPadre):
        self.marcoErrores = ctk.CTkFrame(contenedorPadre, corner_radius=10,
                                         height=self.alturaErrores)
        self.marcoErrores.grid(row=2, column=0, columnspan=2,
                               sticky="nsew", padx=12, pady=(0, 12))
        self.marcoErrores.grid_propagate(False)   # respeta la altura fijada
        self.marcoErrores.rowconfigure(1, weight=1)
        self.marcoErrores.columnconfigure(0, weight=1)

        encabezado = ctk.CTkFrame(self.marcoErrores, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))
        encabezado.columnconfigure(0, weight=1)
        ctk.CTkLabel(encabezado, text="Errores",
                     font=self.fuenteEtiqueta, anchor="w",
                     text_color=("#C53030", "#F87171")).grid(
                         row=0, column=0, sticky="w")
        ctk.CTkLabel(encabezado,
                     text="↕  arrastra la barra superior para expandir",
                     font=self.fuenteSubtitulo,
                     text_color=("gray45", "gray55")).grid(
                         row=0, column=1, sticky="e")

        self.textoErrores = ctk.CTkTextbox(
            self.marcoErrores, font=self.fuenteMonoChica, wrap="none",
            activate_scrollbars=True, state="disabled")
        self.textoErrores.grid(row=1, column=0, sticky="nsew",
                               padx=12, pady=(0, 12))


    def construirPaginaResultados(self):
        pagina = self.paginaTablas
        pagina.columnconfigure(0, weight=1)
        pagina.rowconfigure(2, weight=1)        # area de contenido crece

        # fila 0: barra superior (volver + titulo)
        barra = ctk.CTkFrame(pagina, fg_color="transparent")
        barra.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        ctk.CTkButton(barra, text="←  Volver al editor", width=180,
                      font=self.fuenteBoton,
                      command=self.mostrarPaginaPrincipal).pack(side="left")
        ctk.CTkLabel(barra, text="Resultados del compilador",
                     font=self.fuenteSubtitulo,
                     text_color=("gray40", "gray60")).pack(side="left", padx=14)

        # fila 1: selector de vistas
        self.construirSelectorVistas(pagina)

        # fila 2: area que contiene las vistas apiladas
        self.areaVistas = ctk.CTkFrame(pagina, fg_color="transparent")
        self.areaVistas.grid(row=2, column=0, sticky="nsew")
        self.areaVistas.rowconfigure(0, weight=1)
        self.areaVistas.columnconfigure(0, weight=1)

        self.vistaLexico = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaSintactico = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaLexico.grid(row=0, column=0, sticky="nsew")
        self.vistaSintactico.grid(row=0, column=0, sticky="nsew")

        self.vistaSemantico = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaSemantico.grid(row=0, column=0, sticky="nsew")

        self.vistaRecorridoTabla = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaRecorridoTabla.grid(row=0, column=0, sticky="nsew")

        self.vistaIntermedio = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaIntermedio.grid(row=0, column=0, sticky="nsew")

        self.vistaOptimizacion = ctk.CTkFrame(self.areaVistas, fg_color="transparent")
        self.vistaOptimizacion.grid(row=0, column=0, sticky="nsew")

        

        self.construirVistaLexico(self.vistaLexico)
        self.construirVistaSintactico(self.vistaSintactico)
        self.construirVistaSemantico(self.vistaSemantico)
        self.construirVistaRecorridoTabla(self.vistaRecorridoTabla)
        self.construirVistaIntermedio(self.vistaIntermedio)
        self.construirVistaOptimizacion(self.vistaOptimizacion)



    def construirSelectorVistas(self, contenedorPadre):
        selector = ctk.CTkFrame(contenedorPadre, fg_color="transparent")
        selector.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))

        self.botonesVista = {}
        # (texto, activo, accion)
        vistas = [
            ("Tabla léxico",         True,  self.mostrarVistaLexico),
            ("Recorrido sintáctico", True,  self.mostrarVistaSintactico),
            ("Semántico",            True,  self.mostrarVistaSemantico),
            ("Recorrido Semantico",    True, self.mostrarVistaRecorridoTabla),
            ("Código intermedio",    True,  self.mostrarVistaIntermedio),
            ("Optimización",         True,  self.mostrarVistaOptimizacion),
            ("Código objeto",        False, None),
        ]
        for nombre, activo, accion in vistas:
            boton = ctk.CTkButton(
                selector, text=nombre, height=32, font=self.fuenteBoton,
                state="normal" if activo else "disabled",
                command=accion if accion else (lambda: None))
            boton.pack(side="left", padx=(0, 8))
            self.botonesVista[nombre] = boton

    def resaltarBotonVista(self, nombreActivo):
        """Pinta de verde el boton de la vista activa; el resto, color normal."""
        for nombre, boton in self.botonesVista.items():
            if boton.cget("state") == "disabled":
                continue
            if nombre == nombreActivo:
                boton.configure(fg_color="#0E9F6E", hover_color="#0B7E58")
            else:
                boton.configure(fg_color=self.colorBotonDefecto,
                                hover_color=self.colorHoverDefecto)

    def mostrarVistaLexico(self):
        self.vistaLexico.tkraise()
        self.resaltarBotonVista("Tabla léxico")

    def mostrarVistaSintactico(self):
        self.actualizarRecorridoSintactico()
        self.vistaSintactico.tkraise()
        self.resaltarBotonVista("Recorrido sintáctico")

    def mostrarVistaSemantico(self):
        self.vistaSemantico.tkraise()
        self.resaltarBotonVista("Semántico")
        self.update_idletasks()
        self.actualizarArbolMostrado()

    def mostrarVistaRecorridoTabla(self):         
        self.vistaRecorridoTabla.tkraise()   
        self.resaltarBotonVista("Recorrido Semantico")  


    def mostrarVistaIntermedio(self):
        self.vistaIntermedio.tkraise()
        self.resaltarBotonVista("Código intermedio")

    def mostrarVistaOptimizacion(self):
        self.poblarOptimizacion()
        self.vistaOptimizacion.tkraise()
        self.resaltarBotonVista("Optimización")

    # Optimizacion: arriba codigo original y optimizado, abajo la tabla de cambios
    def construirVistaOptimizacion(self, contenedor):
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(0, weight=3)
        contenedor.rowconfigure(1, weight=2)

        self.textoCodigoOriginal, _ = self.construirPanelCodigo(
            contenedor, 0, "Código original", (12, 6))
        self.textoCodigoOptimizado, self.etiquetaOptimizado = self.construirPanelCodigo(
            contenedor, 1, "Código optimizado (final)", (6, 12))
        self.indiceCambio = -1      # -1 = se ve el codigo final
        self.mapaLineasOriginal = {}

        marco = ctk.CTkFrame(contenedor, corner_radius=10)
        marco.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=12, pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)
        encabezado = ctk.CTkFrame(marco, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
        ctk.CTkLabel(encabezado, text="Cambios aplicados (en orden)",
                     font=self.fuenteEtiqueta).pack(side="left")
        ctk.CTkLabel(encabezado, text="doble clic en un cambio para ver cómo quedó el código",
                     font=self.fuenteSubtitulo,
                     text_color=("gray45", "gray55")).pack(side="left", padx=12)
        ctk.CTkButton(encabezado, text="Ver final", width=90, height=28,
                      command=self.verCodigoFinal).pack(side="right", padx=(6, 0))
        ctk.CTkButton(encabezado, text="▶", width=36, height=28,
                      command=lambda: self.verCambio(self.indiceCambio + 1)).pack(side="right", padx=(6, 0))
        ctk.CTkButton(encabezado, text="◀", width=36, height=28,
                      command=lambda: self.verCambio(self.indiceCambio - 1)).pack(side="right")

        # una columna por optimizacion; la clave es el nombre que pone la clase Optimizacion
        columnasOpt = [
            ("Precalculo de expresiones constantes", "Precálculo de expresiones constantes"),
            ("Eliminacion de secuencias nulas",      "Eliminación de secuencias nulas"),
            ("Reduccion de potencia",                "Reducción de potencia"),
            ("Propagacion de copias",                "Propagación de copias"),
        ]
        zonaTablas = ctk.CTkFrame(marco, fg_color="transparent")
        zonaTablas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        zonaTablas.rowconfigure(0, weight=1)

        self.tablasOptimizacion = {}     # nombre de la optimizacion -> su tabla
        self.titulosOptimizacion = {}    # nombre -> etiqueta del titulo (lleva el conteo)
        self.filaACambio = {}            # (tabla, fila) -> numero de cambio en orden
        self.cambioAFila = []            # numero de cambio -> (tabla, fila)
        for col, (clave, titulo) in enumerate(columnasOpt):
            zonaTablas.columnconfigure(col, weight=1, uniform="opt")
            columna = ctk.CTkFrame(zonaTablas, fg_color="transparent")
            columna.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 4, 0))
            columna.rowconfigure(1, weight=1)
            columna.columnconfigure(0, weight=1)

            etiqueta = ctk.CTkLabel(columna, text=titulo, font=self.fuenteEtiqueta, anchor="w")
            etiqueta.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))

            # cada cambio ocupa 3 renglones (vuelta y linea / antes / despues), asi el
            # codigo usa todo el ancho de la columna y no se corta
            tabla = ttk.Treeview(columna, columns=("Cambio",),
                                 show="", style="Solaris.Treeview")
            tabla.column("Cambio", width=260, minwidth=200, anchor="w", stretch=True)
            barraVertical = ctk.CTkScrollbar(columna, command=tabla.yview)
            barraHorizontal = ctk.CTkScrollbar(columna, orientation="horizontal",
                                               command=tabla.xview)
            tabla.configure(yscrollcommand=barraVertical.set,
                            xscrollcommand=barraHorizontal.set)
            tabla.grid(row=1, column=0, sticky="nsew")
            barraVertical.grid(row=1, column=1, sticky="ns")
            barraHorizontal.grid(row=2, column=0, sticky="ew")
            tabla.bind("<Double-1>", lambda e, t=tabla: self.alDobleClicCambio(e, t))
            tabla.bind("<Return>", lambda e, t=tabla: self.alDobleClicCambio(e, t))
            tabla.bind("<Motion>", lambda e, t=tabla: self.mostrarDetalleCambio(e, t))
            tabla.bind("<Leave>", lambda e: self.ocultarDetalleCambio())

            self.tablasOptimizacion[clave] = tabla
            self.titulosOptimizacion[clave] = (etiqueta, titulo)
        self.ventanaDetalle = None

    def mostrarDetalleCambio(self, evento, tabla):
        """Al pasar el mouse por un cambio muestra el antes y el despues completos."""
        fila = tabla.identify_row(evento.y)
        optim = self.optimizacionActual
        if optim is None or not fila or (tabla, fila) not in self.filaACambio:
            self.ocultarDetalleCambio()
            return
        i = self.filaACambio[(tabla, fila)]
        texto = (f"Vuelta {optim.regVuelta[i]}  ·  Línea {optim.regLinea[i]}\n"
                 f"Antes:    {optim.regAntes[i]}\n"
                 f"Después:  {optim.regDespues[i]}")
        if self.ventanaDetalle is None:
            self.ventanaDetalle = tk.Toplevel(self)
            self.ventanaDetalle.overrideredirect(True)
            self.etiquetaDetalle = tk.Label(self.ventanaDetalle, justify="left",
                                            font=FUENTE_TABLA, padx=8, pady=6,
                                            relief="solid", borderwidth=1)
            self.etiquetaDetalle.pack()
        self.etiquetaDetalle.configure(text=texto, bg=colorTema("tablaFondo"),
                                       fg=colorTema("tablaTexto"))
        self.ventanaDetalle.geometry(f"+{evento.x_root + 16}+{evento.y_root + 14}")
        self.ventanaDetalle.deiconify()
        self.ventanaDetalle.lift()

    def ocultarDetalleCambio(self):
        if self.ventanaDetalle is not None:
            self.ventanaDetalle.withdraw()

    def alDobleClicCambio(self, evento, tabla):
        # con Enter se usa la fila seleccionada, con doble clic la que esta bajo el mouse
        if evento.keysym == "Return":
            fila = tabla.focus()
        else:
            fila = tabla.identify_row(evento.y)
        if fila and (tabla, fila) in self.filaACambio:
            self.verCambio(self.filaACambio[(tabla, fila)])

    def verCambio(self, indice):
        """Muestra el codigo como quedo justo despues del cambio indicado."""
        optim = self.optimizacionActual
        if optim is None or len(optim.regOpt) == 0:
            return
        indice = max(0, min(indice, len(optim.regOpt) - 1))
        self.indiceCambio = indice

        # el cambio se marca en la columna de su optimizacion y en las demas se quita
        for tabla in self.tablasOptimizacion.values():
            tabla.selection_remove(tabla.selection())
        tabla, filas = self.cambioAFila[indice]
        tabla.selection_set(filas)
        tabla.focus(filas[0])
        tabla.see(filas[-1])
        tabla.see(filas[0])

        self.ponerTexto(self.textoCodigoOptimizado, "\n".join(optim.regCodigo[indice]))
        self.etiquetaOptimizado.configure(
            text=f"Código tras el cambio {indice + 1} de {len(optim.regOpt)}  ·  "
                 f"{optim.regOpt[indice]} (vuelta {optim.regVuelta[indice]})")
        self.resaltarLinea(self.textoCodigoOptimizado, optim.regLinCod[indice])
        self.resaltarLinea(self.textoCodigoOriginal,
                           self.mapaLineasOriginal.get(optim.regLinea[indice], -1))

    def verCodigoFinal(self):
        optim = self.optimizacionActual
        self.indiceCambio = -1
        for tabla in self.tablasOptimizacion.values():
            tabla.selection_remove(tabla.selection())
        self.etiquetaOptimizado.configure(text="Código optimizado (final)")
        if optim is not None:
            self.ponerTexto(self.textoCodigoOptimizado, "\n".join(optim.codOpt))
        self.resaltarLinea(self.textoCodigoOptimizado, -1)
        self.resaltarLinea(self.textoCodigoOriginal, -1)

    def resaltarLinea(self, caja, renglon):
        """Pinta un renglon (0 = el primero) de la caja; -1 quita el resaltado."""
        caja.tag_remove("cambio", "1.0", "end")
        caja.tag_config("cambio", background=colorTema("resaltado"))
        if renglon >= 0:
            caja.tag_add("cambio", f"{renglon + 1}.0", f"{renglon + 1}.end+1c")
            caja.see(f"{renglon + 1}.0")

    def construirPanelCodigo(self, contenedorPadre, columnaGrid, titulo, padX):
        marco = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marco.grid(row=0, column=columnaGrid, sticky="nsew", padx=padX, pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)
        etiqueta = ctk.CTkLabel(marco, text=titulo, font=self.fuenteEtiqueta, anchor="w")
        etiqueta.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
        texto = ctk.CTkTextbox(marco, font=self.fuenteMono, wrap="none",
                               activate_scrollbars=True, state="disabled")
        texto.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        return texto, etiqueta

    def ponerTexto(self, caja, texto):
        caja.configure(state="normal")
        caja.delete("1.0", "end")
        caja.insert("end", texto)
        caja.configure(state="disabled")

    def poblarOptimizacion(self):
        optim = self.optimizacionActual
        for clave, tabla in self.tablasOptimizacion.items():
            tabla.delete(*tabla.get_children())
            etiqueta, titulo = self.titulosOptimizacion[clave]
            etiqueta.configure(text=titulo)
        self.filaACambio = {}
        self.cambioAFila = []
        if optim is None:
            aviso = ("Aún no se ha ejecutado la optimización.\n"
                     "Vuelve al editor y pulsa el botón «Optimización».")
            self.ponerTexto(self.textoCodigoOriginal, aviso)
            self.ponerTexto(self.textoCodigoOptimizado, "")
            return

        # el original con sus numeros de linea reales, asi cuadra con la columna Línea
        lineasOriginal = []
        self.mapaLineasOriginal = {}   # numero de linea real -> renglon en la caja
        for numero, linea in enumerate(optim.lineas, start=1):
            if linea.strip():
                self.mapaLineasOriginal[numero] = len(lineasOriginal)
                lineasOriginal.append(f"{numero:>3}  {linea.rstrip()}")
        self.ponerTexto(self.textoCodigoOriginal, "\n".join(lineasOriginal))
        self.ponerTexto(self.textoCodigoOptimizado, "\n".join(optim.codOpt))

        # cada cambio va a la columna de su optimizacion, pero se guarda su numero en orden
        # para que las flechas y el doble clic sigan el orden en que se aplicaron
        cuantos = {}
        for tabla in self.tablasOptimizacion.values():
            tabla.tag_configure("par", background=colorTema("filaPar"))
            # los cambios se alternan con un fondo un poco mas oscuro pa que no se revuelvan
            tabla.tag_configure("impar", background=colorTema("tablaEncabezado"))
            tabla.tag_configure("encabezado", font=FUENTE_TABLA_ENC)
            tabla.tag_configure("despues", foreground="#0E9F6E")
            cuantos[tabla] = 0
        for indice in range(len(optim.regOpt)):
            tabla = self.tablasOptimizacion.get(optim.regOpt[indice])
            if tabla is None:
                tabla = list(self.tablasOptimizacion.values())[0]
            fondo = "par" if cuantos[tabla] % 2 == 0 else "impar"
            cuantos[tabla] += 1
            filas = [
                tabla.insert("", "end", tags=(fondo, "encabezado"),
                             values=(f"Vuelta {optim.regVuelta[indice]}  ·  Línea {optim.regLinea[indice]}",)),
                tabla.insert("", "end", tags=(fondo,),
                             values=(f"antes:   {optim.regAntes[indice]}",)),
                tabla.insert("", "end", tags=(fondo, "despues"),
                             values=(f"después: {optim.regDespues[indice]}",)),
            ]
            for fila in filas:
                self.filaACambio[(tabla, fila)] = indice
            self.cambioAFila.append((tabla, filas))
        # en el titulo de cada columna cuantos cambios hizo
        for clave, tabla in self.tablasOptimizacion.items():
            etiqueta, titulo = self.titulosOptimizacion[clave]
            etiqueta.configure(text=f"{titulo} ({cuantos[tabla]})")
            self.ajustarColumnas(tabla, minimo=240)
            tabla.yview_moveto(0)
        self.verCodigoFinal()

    def analizarOptimizacion(self):
        if self.codigoCambio():
            return
        try:
            optimizacion = Optimizacion(self.analizadorLexico)
            optimizacion.optimiza()
        except Exception as error:
            messagebox.showerror(
                "Error en optimización",
                f"El optimizador lanzó un error:\n{error}")
            self.establecerEstado("error optimización", "#C81E1E")
            return

        self.optimizacionActual = optimizacion
        if len(optimizacion.regOpt) == 0:
            messagebox.showinfo(
                "Sin cambios",
                "No se encontró nada que optimizar; el código queda igual.")
        self.poblarTablas()
        self.paginaTablas.tkraise()
        self.mostrarVistaOptimizacion()
        self.establecerEstado("Optimización ok", "#0E9F6E")
 
    # Codigo intermedio: la vista se divide en 4 paneles
    def construirVistaIntermedio(self, contenedor):
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=5)   # notacion polaca
        contenedor.columnconfigure(1, weight=2)   # p-code
        contenedor.columnconfigure(2, weight=4)   # triplos
        contenedor.columnconfigure(3, weight=5)   # cuadruplos
 
        self.tablaPolaca = self.construirPanelIntermedio(
            contenedor, 0, "Notación polaca",
            ("Pila1", "Pila2", "Cadena"), [130, 90, 260])
        self.tablaPCode = self.construirPanelIntermedio(
            contenedor, 1, "P-Code",
            ("P-Code",), [90])
        self.tablaTriplos = self.construirPanelIntermedio(
            contenedor, 2, "Tríplos",
            ("Dirección", "Operador", "Operando1", "Operando2"), [70, 70, 80, 80])
        self.tablaCuadruplos = self.construirPanelIntermedio(
            contenedor, 3, "Cuádruplos",
            ("Operador", "Operando1", "Operando2", "Auxiliar"), [70, 80, 80, 80])
 
    def construirPanelIntermedio(self, contenedorPadre, columnaGrid, titulo, columnas, anchos):
        # cada panel es un marco con su titulo y su tabla (mismo estilo q la tabla de tokens)
        if columnaGrid == 0:
            padX = (12, 6)
        elif columnaGrid == 3:
            padX = (6, 12)
        else:
            padX = (6, 6)
        marco = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marco.grid(row=0, column=columnaGrid, sticky="nsew", padx=padX, pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)
 
        ctk.CTkLabel(marco, text=titulo, font=self.fuenteEtiqueta,
                     anchor="w").grid(row=0, column=0, sticky="ew",
                                      padx=14, pady=(12, 6))
 
        marcoTabla = ctk.CTkFrame(marco, fg_color="transparent")
        marcoTabla.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        marcoTabla.rowconfigure(0, weight=1)
        marcoTabla.columnconfigure(0, weight=1)
 
        tabla = ttk.Treeview(marcoTabla, columns=columnas,
                             show="headings", style="Solaris.Treeview")
        for columna, ancho in zip(columnas, anchos):
            tabla.heading(columna, text=columna)
            tabla.column(columna, width=ancho, anchor="w", stretch=True)
 
        barraVertical = ctk.CTkScrollbar(marcoTabla, command=tabla.yview)
        barraHorizontal = ctk.CTkScrollbar(marcoTabla, orientation="horizontal",
                                           command=tabla.xview)
        tabla.configure(yscrollcommand=barraVertical.set,
                        xscrollcommand=barraHorizontal.set)
        tabla.grid(row=0, column=0, sticky="nsew")
        barraVertical.grid(row=0, column=1, sticky="ns")
        barraHorizontal.grid(row=1, column=0, sticky="ew")
        return tabla
 
    def ajustarColumnas(self, tabla, minimo=50):
        # cada columna del ancho de su texto mas largo; asi nada se corta y la barra
        # horizontal si puede desplazar (con stretch y sin minwidth la columna se encogia)
        fuente = tkfont.Font(font=FUENTE_TABLA_ENC)
        filas = tabla.get_children()
        for numCol, columna in enumerate(tabla["columns"]):
            masLargo = str(tabla.heading(columna, "text"))
            for fila in filas:
                valores = tabla.item(fila, "values")
                if numCol < len(valores) and len(str(valores[numCol])) > len(masLargo):
                    masLargo = str(valores[numCol])
            ancho = max(minimo, fuente.measure(masLargo) + 24)
            tabla.column(columna, width=ancho, minwidth=ancho, stretch=True)
        tabla.xview_moveto(0)

    def report_callback_exception(self, tipo, valor, rastro):
        # cualquier error que no se esperaba se avisa en una ventana en vez de quedarse callado
        messagebox.showerror("Error inesperado",
                             f"Ocurrió un error y la acción no se completó:\n{valor}")
        self.establecerEstado("error", "#C81E1E")

    def codigoCambio(self):
        # si el codigo del editor ya no es el que se analizo, las fases de despues no sirven
        if self.analizadorLexico is None:
            messagebox.showinfo("Sin análisis",
                                "Ejecuta primero el análisis Léxico.")
            return True
        if self.editorCodigo.get("1.0", "end") != self.codigoAnalizado:
            messagebox.showwarning(
                "El código cambió",
                "Modificaste el código después de analizarlo.\n"
                "Vuelve a ejecutar el análisis Léxico.")
            return True
        return False

    def llenaTablaIntermedia(self, tabla, listas):
        # listas = una lista por columna, todas del mismo largo
        tabla.delete(*tabla.get_children())
        tabla.tag_configure("par", background=colorTema("filaPar"))
        tabla.tag_configure("impar", background=colorTema("filaImpar"))
        for indice in range(len(listas[0])):
            valores = []
            for lista in listas:
                valores.append(lista[indice])
            etiqueta = "par" if indice % 2 == 0 else "impar"
            tabla.insert("", "end", tags=(etiqueta,), values=tuple(valores))
        self.ajustarColumnas(tabla)
 
    def poblarIntermedio(self):
        inter = self.intermedioActual
        self.llenaTablaIntermedia(self.tablaPolaca, inter.tabPolaca)
        self.llenaTablaIntermedia(self.tablaPCode, inter.tabPcode)
        self.llenaTablaIntermedia(self.tablaTriplos, inter.tabTriplos)
        self.llenaTablaIntermedia(self.tablaCuadruplos, inter.tabCuadruplos)
 
    def analizarIntermedio(self):
        if self.codigoCambio():
            return
        try:
            intermedio = Intermedio(self.analizadorLexico)
            intermedio.sacaIntermedio()
        except Exception as error:
            messagebox.showerror(
                "Error en código intermedio",
                f"El generador de código intermedio lanzó un error:\n{error}")
            self.establecerEstado("error intermedio", "#C81E1E")
            return
 
        # la optimizacion va despues del intermedio, aunque no haya operaciones
        self.botonesFases["Optimización"].configure(state="normal")

        # se guarda aunque venga vacio, asi las tablas se limpian y no queda lo anterior
        self.intermedioActual = intermedio
        self.poblarIntermedio()

        if len(intermedio.asigna) == 0:
            messagebox.showinfo(
                "Sin operaciones",
                "No hay expresiones aritméticas para generar código intermedio.")
            return
        self.establecerEstado("Intermedio ok", "#0E9F6E")
 
 





    def construirVistaLexico(self, contenedor):
        contenedor.columnconfigure(0, weight=3)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(0, weight=1)
        self.construirTablaTokens(contenedor)
        self.construirTablaSimbolos(contenedor)

    def aplicarEstiloTabla(self):
        """Configura el estilo del Treeview segun el tema activo."""
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure("Solaris.Treeview",
                         background=colorTema("tablaFondo"),
                         foreground=colorTema("tablaTexto"),
                         fieldbackground=colorTema("tablaFondo"),
                         font=FUENTE_TABLA, rowheight=24, borderwidth=0)
        estilo.configure("Solaris.Treeview.Heading",
                         background=colorTema("tablaEncabezado"),
                         foreground=colorTema("tablaTexto"),
                         font=FUENTE_TABLA_ENC, relief="flat")
        estilo.map("Solaris.Treeview",
                   background=[("selected", colorTema("tablaSeleccion"))],
                   foreground=[("selected", "#FFFFFF")])

    def construirTablaTokens(self, contenedorPadre):
        marco = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marco.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)

        ctk.CTkLabel(marco, text="Tabla de tokens", font=self.fuenteEtiqueta,
                     anchor="w").grid(row=0, column=0, sticky="ew",
                                      padx=14, pady=(12, 6))

        self.aplicarEstiloTabla()
        marcoTabla = ctk.CTkFrame(marco, fg_color="transparent")
        marcoTabla.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        marcoTabla.rowconfigure(0, weight=1)
        marcoTabla.columnconfigure(0, weight=1)

        columnas = ("Token", "Tipo", "Primera línea", "Repeticiones")
        self.tablaTokens = ttk.Treeview(marcoTabla, columns=columnas,
                                        show="headings", style="Solaris.Treeview")
        anchos = [170, 130, 100, 220]
        for columna, ancho in zip(columnas, anchos):
            self.tablaTokens.heading(columna, text=columna)
            self.tablaTokens.column(columna, width=ancho, anchor="w", stretch=True)

        barraVertical = ctk.CTkScrollbar(marcoTabla,
                                         command=self.tablaTokens.yview)
        barraHorizontal = ctk.CTkScrollbar(marcoTabla, orientation="horizontal",
                                           command=self.tablaTokens.xview)
        self.tablaTokens.configure(yscrollcommand=barraVertical.set,
                                   xscrollcommand=barraHorizontal.set)
        self.tablaTokens.grid(row=0, column=0, sticky="nsew")
        barraVertical.grid(row=0, column=1, sticky="ns")
        barraHorizontal.grid(row=1, column=0, sticky="ew")

    def construirTablaSimbolos(self, contenedorPadre):
        marco = ctk.CTkFrame(contenedorPadre, corner_radius=10)
        marco.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)

        ctk.CTkLabel(marco, text="Tabla de símbolos", font=self.fuenteEtiqueta,
                     anchor="w", text_color=("#0E9F6E", "#34D399")).grid(
                         row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        marcoTabla = ctk.CTkFrame(marco, fg_color="transparent")
        marcoTabla.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        marcoTabla.rowconfigure(0, weight=1)
        marcoTabla.columnconfigure(0, weight=1)

        columnas = ("#", "Variable", "Tipo")
        self.tablaSimbolos = ttk.Treeview(marcoTabla, columns=columnas,
                                          show="headings", style="Solaris.Treeview")
        anchos = [40, 110, 80]
        for columna, ancho in zip(columnas, anchos):
            self.tablaSimbolos.heading(columna, text=columna)
            self.tablaSimbolos.column(columna, width=ancho, anchor="w", stretch=True)

        barraVertical = ctk.CTkScrollbar(marcoTabla,
                                         command=self.tablaSimbolos.yview)
        barraHorizontal = ctk.CTkScrollbar(marcoTabla, orientation="horizontal",
                                           command=self.tablaSimbolos.xview)
        self.tablaSimbolos.configure(yscrollcommand=barraVertical.set,
                                     xscrollcommand=barraHorizontal.set)
        self.tablaSimbolos.grid(row=0, column=0, sticky="nsew")
        barraVertical.grid(row=0, column=1, sticky="ns")
        barraHorizontal.grid(row=1, column=0, sticky="ew")

    # REcorrido sintactico completo
    def construirVistaSintactico(self, contenedor):
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        marco = ctk.CTkFrame(contenedor, corner_radius=10)
        marco.grid(row=0, column=0, sticky="nsew", padx=12, pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)

        ctk.CTkLabel(marco, text="Recorrido del análisis sintáctico",
                     font=self.fuenteEtiqueta, anchor="w").grid(
                         row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        self.textoRecorrido = ctk.CTkTextbox(
            marco, font=self.fuenteMonoChica, wrap="none",
            activate_scrollbars=True, state="disabled")
        self.textoRecorrido.grid(row=1, column=0, sticky="nsew",
                                 padx=12, pady=(0, 12))

    def actualizarRecorridoSintactico(self):
        self.textoRecorrido.configure(state="normal")
        self.textoRecorrido.delete("1.0", "end")
        if self.recorridoSintactico.strip():
            self.textoRecorrido.insert("end", self.recorridoSintactico)
        else:
            self.textoRecorrido.insert(
                "end",
                "Aún no se ha ejecutado el análisis sintáctico.\n"
                "Vuelve al editor y pulsa el botón «Sintáctico».")
        self.textoRecorrido.configure(state="disabled")


    def construirVistaSemantico(self, contenedor):
        contenedor.rowconfigure(1, weight=1)
        contenedor.columnconfigure(0, weight=1)

        barraNav = ctk.CTkFrame(contenedor, fg_color="transparent")
        barraNav.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkButton(barraNav, text="←", width=36,
                    command=self.arbolAnterior).pack(side="left", padx=4)
        self.etiquetaArbolActual = ctk.CTkLabel(barraNav, text="—",
                                                font=self.fuenteEtiqueta)
        self.etiquetaArbolActual.pack(side="left", padx=8)
        ctk.CTkButton(barraNav, text="→", width=36,
                    command=self.arbolSiguiente).pack(side="left", padx=4)

        raiz_vacia = arbol_desde_dict({"top": "Sin análisis semántico aún"})
        self.visorSemantico = VisorArbolSemantico(contenedor, raiz_vacia)
        self.visorSemantico.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)


    def construirVistaRecorridoTabla(self, contenedor):
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        marco = ctk.CTkFrame(contenedor, corner_radius=10)
        marco.grid(row=0, column=0, sticky="nsew", padx=12, pady=(0, 12))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)

        ctk.CTkLabel(marco, text="Gramática de operaciones (atribuida)",
                    font=self.fuenteEtiqueta, anchor="w").grid(
                        row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        marcoTabla = ctk.CTkFrame(marco, fg_color="transparent")
        marcoTabla.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        marcoTabla.rowconfigure(0, weight=1)
        marcoTabla.columnconfigure(0, weight=1)

        columnas = ("Gramática", "Gramática atribuida (.valor)")
        self.tablaRecorrido = ttk.Treeview(marcoTabla, columns=columnas,
                                        show="headings", style="Solaris.Treeview")
        # cada columna del ancho de su renglon mas largo (en negritas pa q quepan las verdes)
        fuenteEnc = tkfont.Font(font=FUENTE_TABLA_ENC)
        for numCol, columna in enumerate(columnas):
            masLargo = columna
            for fila in GRAMATICA_OPERACION:
                if len(fila[numCol]) > len(masLargo):
                    masLargo = fila[numCol]
            ancho = fuenteEnc.measure(masLargo) + 24
            self.tablaRecorrido.heading(columna, text=columna)
            self.tablaRecorrido.column(columna, width=ancho, minwidth=ancho, anchor="w", stretch=True)
        barraVertical = ctk.CTkScrollbar(marcoTabla, command=self.tablaRecorrido.yview)
        barraHorizontal = ctk.CTkScrollbar(marcoTabla, orientation="horizontal",
                                           command=self.tablaRecorrido.xview)
        self.tablaRecorrido.configure(yscrollcommand=barraVertical.set,
                                      xscrollcommand=barraHorizontal.set)
        self.tablaRecorrido.grid(row=0, column=0, sticky="nsew")
        barraVertical.grid(row=0, column=1, sticky="ns")
        barraHorizontal.grid(row=1, column=0, sticky="ew")

        self.tablaRecorrido.tag_configure("par", background=colorTema("filaPar"))
        self.tablaRecorrido.tag_configure("impar", background=colorTema("filaImpar"))

        # filas que llevan a las operaciones aritmeticas: negritas y en verde
        self.tablaRecorrido.tag_configure("parOperacion", background=colorTema("filaPar"),
                                        foreground="#0E9F6E", font=FUENTE_TABLA_ENC)
        self.tablaRecorrido.tag_configure("imparOperacion", background=colorTema("filaImpar"),
                                        foreground="#0E9F6E", font=FUENTE_TABLA_ENC)

        for i, (izq, der, esOperacion) in enumerate(GRAMATICA_OPERACION):
            if esOperacion:
                etiqueta = "parOperacion" if i % 2 == 0 else "imparOperacion"
            else:
                etiqueta = "par" if i % 2 == 0 else "impar"
            self.tablaRecorrido.insert("", "end", tags=(etiqueta,), values=(izq, der))


    def cargarArbolDesdeArchivo(self, ruta):
        """Carga un árbol semántico de prueba desde un archivo JSON."""
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError) as error:
            # si algo falla, se muestra un árbol vacío en vez de romper la app
            return {"top": f"Error al cargar árbol: {error}"}

    def poblarTablas(self):
        lexico = self.analizadorLexico

        self.tablaTokens.delete(*self.tablaTokens.get_children())
        self.tablaSimbolos.delete(*self.tablaSimbolos.get_children())

        self.tablaTokens.tag_configure("par", background=colorTema("filaPar"))
        self.tablaTokens.tag_configure("impar", background=colorTema("filaImpar"))
        self.tablaSimbolos.tag_configure("par", background=colorTema("filaPar"))
        self.tablaSimbolos.tag_configure("impar", background=colorTema("filaImpar"))

        # Tabla de tokens: tok / tiTok / linTok / repTok 
        for indice in range(len(lexico.tok)):
            lexema = lexico.tok[indice]
            tipo = lexico.tiTok[indice]
            linea = lexico.linTok[indice]
            repeticiones = lexico.repTok[indice]
            textoRepeticiones = (", ".join(map(str, repeticiones))
                                 if repeticiones else "-")
            etiqueta = "par" if indice % 2 == 0 else "impar"
            self.tablaTokens.insert(
                "", "end", tags=(etiqueta,),
                values=(lexema, tipo, linea, textoRepeticiones))

        # Tabla de simbolos, el tipo sale de la tabla q llena el semantico (si ya se corrio)
        fila = 0
        for indice in range(len(lexico.tok)):
            if lexico.tiTok[indice] == "Identificador":
                tipo = "—"
                if lexico.tok[indice] in lexico.varTipo:
                    tipo = lexico.tipoVar[lexico.varTipo.index(lexico.tok[indice])]
                elif len(lexico.varTipo) > 0:
                    tipo = "no declarada"
                etiqueta = "par" if fila % 2 == 0 else "impar"
                self.tablaSimbolos.insert(
                    "", "end", tags=(etiqueta,),
                    values=(fila, lexico.tok[indice], tipo))
                fila += 1
        self.ajustarColumnas(self.tablaTokens)
        self.ajustarColumnas(self.tablaSimbolos, minimo=40)

 
    # Acciones
    def poblarInformacion(self):
        informacion = (
            "Compilador:    Beta\n"
            "Lenguaje:      Solaris-Lang\n"
            "Fases activas: Léxico, Sintáctico,\n"
            "               Semántico, Intermedio,\n"
            "               Optimización\n"
            "\n"
            "Tipos soportados:\n"
            "  Ent  - Entero\n"
            "  Dec  - Decimal\n"
            "  Ban  - Booleano\n"
            "  Sim  - Simbolo (1 char)\n"
            "  Sen  - Cadena\n"
            "\n"
            "Palabras reservadas:\n"
            "  Begin, End, Ent, Dec,\n"
            "  Ban, Sim, Sen\n"
        )
        self.textoInformacion.configure(state="normal")
        self.textoInformacion.delete("1.0", "end")
        self.textoInformacion.insert("end", informacion)
        self.textoInformacion.configure(state="disabled")

    def cargarArchivo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo de código",
            filetypes=[("Archivos de texto", "*.txt *.sol *.sl"),
                       ("Todos", "*.*")])
        if not ruta:
            return
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                contenido = archivo.read()
            self.editorCodigo.delete("1.0", "end")
            self.editorCodigo.insert("end", contenido)
            self.dibujarNumerosLinea()
            # codigo nuevo: lo de antes ya no aplica, hay que volver a empezar por el lexico
            self.analizadorLexico = None
            self.botonesFases["Sintáctico"].configure(state="disabled")
            self.limpiarResultados()
            self.mostrarErrores([])
            self.establecerEstado("archivo cargado", "#1A56DB")
        except Exception as error:
            messagebox.showerror("Error",
                                 f"No se pudo cargar el archivo:\n{error}")

    def analizarLexico(self):
        codigo = self.editorCodigo.get("1.0", "end")

        descriptor, rutaTemporal = tempfile.mkstemp(suffix=".sol", text=True)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
                archivo.write(codigo)
            # el archivo ya esta cerrado aqui -> SinLex puede abrirlo

            lexico = SinLex(rutaTemporal)

            # SinLex imprime tokens y errores por consola y se captuar la salida
            bufer = io.StringIO()
            with contextlib.redirect_stdout(bufer):
                lexico.anac()
            salida = bufer.getvalue()
        except Exception as error:
            messagebox.showerror("Error en análisis léxico",
                                 f"El analizador léxico lanzó un error:\n{error}")
            self.establecerEstado("error léxico", "#C81E1E")
            return
        finally:
            try:
                os.remove(rutaTemporal)
            except OSError:
                pass

        # un nuevo lexico invalida todo lo que se habia analizado antes
        self.limpiarResultados()
        self.analizadorLexico = lexico
        self.codigoAnalizado = codigo
        PALABRAS_ERROR = ("error", "no reconocido", "inválido", "desconocido", "carácter inválido")

        # Solo mostrar errores
        errores = [
            linea.strip() for linea in salida.splitlines()
            if not linea.startswith("Línea ") and any(p in linea.lower() for p in PALABRAS_ERROR)
        ]
        self.mostrarErrores(errores)

        if errores:
            self.establecerEstado("errores léxicos", "#C81E1E")
            self.botonesFases["Sintáctico"].configure(state="disabled")
        else:
            self.establecerEstado("léxico ok", "#0E9F6E")
            self.botonesFases["Sintáctico"].configure(state="normal")

    def analizarSintactico(self):
        # El sintactico parte de lo que produjo el lexico
        if self.codigoCambio():
            return
        if len(self.analizadorLexico.tokComp) == 0:
            messagebox.showinfo("Programa vacío",
                                "No hay código que analizar. El programa debe empezar con Begin.")
            return

        try:
            sintactico = Sinta(self.analizadorLexico)
            sintactico.gram()       # define la gramatica antes de la fun ali()
            sintactico.variable()   # llena la lista de variables
            self.sintactico_actual = sintactico

            # anali() imprime el rastreo por consola: lo capturamos
            bufer = io.StringIO()
            with contextlib.redirect_stdout(bufer):
                sintactico.anali()
            salida = bufer.getvalue()
        except Exception as error:
            messagebox.showerror(
                "Error en análisis sintáctico",
                f"El analizador sintáctico lanzó un error:\n{error}")
            self.establecerEstado("error sintáctico", "#C81E1E")
            return

        # GUardar el recorrido, si es muy largo se recorta pq la caja de texto se traba
        lineasRecorrido = salida.splitlines()
        if len(lineasRecorrido) > 6000:
            omitidas = len(lineasRecorrido) - 5000
            lineasRecorrido = (lineasRecorrido[:4000]
                               + ["", f"... ({omitidas} pasos que no se muestran) ...", ""]
                               + lineasRecorrido[-1000:])
            self.recorridoSintactico = "\n".join(lineasRecorrido)
        else:
            self.recorridoSintactico = salida
        PALABRAS_ERROR = ("error", "no reconocido", "inválido", "desconocido", "carácter inválido", "rechaz", "inesperado")
        # Solo mostrasr los errores del recorrido
        errores = [
                linea.strip() for linea in salida.splitlines()
                if any(p in linea.lower() for p in PALABRAS_ERROR)
            ]
        self.mostrarErrores(errores)

        if errores:
                self.establecerEstado("errores sintácticos", "#C81E1E")
                self.botonesFases["Semántico"].configure(state="disabled")
        else:
            self.establecerEstado("Sintactico ok", "#0E9F6E")
            self.botonesFases["Semántico"].configure(state="normal", command=self.analizarSemantico)

    def analizarSemantico(self):
        if self.codigoCambio():
            return
        try:
            semantico = Semantico(self.analizadorLexico)
            errores = semantico.analiSeman()
        except Exception as error:
            messagebox.showerror("Error en análisis semántico",
                                 f"El analizador semántico lanzó un error:\n{error}")
            self.establecerEstado("error semántico", "#C81E1E")
            return
        self.mostrarErrores(errores)

        if errores:
            # hay errores: solo los mostramos, NO generamos el arbol ni se desbloquea nada
            self.establecerEstado("errores semánticos", "#C81E1E")
            self.arbolesSemanticos = []
            self.indiceArbolActual = 0
            self.actualizarArbolMostrado()
            self.botonesFases["Semántico"].configure(state="disabled")
            self.botonesFases["Código intermedio"].configure(state="disabled")
            self.botonesFases["Optimización"].configure(state="disabled")
            return

        # solo llegamos aqui si el analisis semantico fue limpio
        try:
            self.arbolesSemanticos = semantico.arbolSeman()
        except Exception as error:
            messagebox.showerror("Error en árboles semánticos",
                                 f"No se pudieron armar los árboles:\n{error}")
            self.arbolesSemanticos = []
        self.indiceArbolActual = 0
        self.actualizarArbolMostrado()   # si no hay arboles se ve en blanco, no el anterior

        self.establecerEstado("Semántico ok", "#0E9F6E")
        self.botonesFases["Semántico"].configure(state="normal", command=self.analizarSemantico)
        self.botonesFases["Código intermedio"].configure(state="normal", command=self.analizarIntermedio)


    def probarArbolFijo(self):
        """Boton de debug: carga un arbol fijo para probar SOLO el dibujado,
        sin depender del analisis semantico real."""
        import json
        datosPrueba = json.loads('''
        {
        "top": "operacion",
        "hijos": [
            {"top": "r"},
            {"top": "expr", "hijos": [
                {"top": "a"},
                {"top": "+"},
                {"top": "expr", "hijos": [
                    {"top": "termino", "hijos": [
                        {"top": "b"}, {"top": "*"}, {"top": "c"}
                    ]},
                    {"top": "-"},
                    {"top": "termino", "hijos": [
                        {"top": "d"}, {"top": "/"}, {"top": "e"}
                    ]}
                ]}
            ]}
        ]
        }
        ''')

        self.arbolesSemanticos = [datosPrueba]
        self.indiceArbolActual = 0

        # 1) primero navegamos a la pagina/tab correcta
        self.paginaTablas.tkraise()
        self.mostrarVistaSemantico()
        self.establecerEstado("debug árbol", "#1A56DB")

        # 2) y HASTA AHORA dibujamos, con el widget ya visible
        self.update_idletasks()
        self.actualizarArbolMostrado()


    def actualizarArbolMostrado(self):
        if not self.arbolesSemanticos:
            raiz = arbol_desde_dict({"top": "No hay operaciones para graficar"})
            self.etiquetaArbolActual.configure(text="—")
        else:
            datos = self.arbolesSemanticos[self.indiceArbolActual]
            raiz = arbol_desde_dict(datos)
            self.etiquetaArbolActual.configure(
                text=f"Árbol {self.indiceArbolActual + 1} de {len(self.arbolesSemanticos)}")
        self.visorSemantico.cargar_arbol(raiz)

    def arbolAnterior(self):
        if self.arbolesSemanticos and self.indiceArbolActual > 0:
            self.indiceArbolActual -= 1
            self.actualizarArbolMostrado()

    def arbolSiguiente(self):
        if self.arbolesSemanticos and self.indiceArbolActual < len(self.arbolesSemanticos) - 1:
            self.indiceArbolActual += 1
            self.actualizarArbolMostrado()



    def mostrarErrores(self, lineas):
        self.textoErrores.configure(state="normal")
        self.textoErrores.delete("1.0", "end")
        if lineas:
            self.textoErrores.insert("end", "\n".join(lineas))
        else:
            self.textoErrores.insert("end", "Sin errores detectados.")
        self.textoErrores.configure(state="disabled")


   

    def limpiarResultados(self):
        """Borra todo lo que dejo un analisis anterior: tablas, recorrido, arbol,
        codigo intermedio y optimizacion. Tambien bloquea las fases de despues."""
        self.recorridoSintactico = ""
        self.arbolesSemanticos = []
        self.indiceArbolActual = 0
        self.intermedioActual = None
        self.optimizacionActual = None

        for tabla in (self.tablaTokens, self.tablaSimbolos, self.tablaPolaca,
                      self.tablaPCode, self.tablaTriplos, self.tablaCuadruplos,
                      *self.tablasOptimizacion.values()):
            tabla.delete(*tabla.get_children())
        self.actualizarRecorridoSintactico()
        self.actualizarArbolMostrado()
        self.poblarOptimizacion()

        for nombre in ("Semántico", "Código intermedio", "Optimización"):
            self.botonesFases[nombre].configure(state="disabled")

    def limpiar(self):
        self.editorCodigo.delete("1.0", "end")
        self.textoErrores.configure(state="normal")
        self.textoErrores.delete("1.0", "end")
        self.textoErrores.configure(state="disabled")

        self.analizadorLexico = None
        self.dibujarNumerosLinea()
        self.botonesFases["Sintáctico"].configure(state="disabled")
        self.limpiarResultados()
        self.establecerEstado("listo")


    # Elegir el tema normaleme sera blanco

    def cambiarTema(self):
        modo = "Dark" if self.interruptorTema.get() else "Light"
        ctk.set_appearance_mode(modo)
        self.reaplicarColoresManuales()

    def reaplicarColoresManuales(self):
      
        self.editorCodigo.configure(
            bg=colorTema("editorFondo"), fg=colorTema("editorTexto"),
            insertbackground=colorTema("editorCursor"),
            selectbackground=colorTema("editorSeleccion"))
        self.lienzoNumeros.configure(bg=colorTema("lienzoFondo"))
        self.dibujarNumerosLinea()

        self.aplicarEstiloTabla()
        for tabla in (self.tablaTokens, self.tablaSimbolos, self.tablaPolaca,
                      self.tablaPCode, self.tablaTriplos, self.tablaCuadruplos,
                      self.tablaRecorrido):
            tabla.tag_configure("par", background=colorTema("filaPar"))
            tabla.tag_configure("impar", background=colorTema("filaImpar"))
        for tabla in (self.tablaRecorrido,):
            tabla.tag_configure("parOperacion", background=colorTema("filaPar"))
            tabla.tag_configure("imparOperacion", background=colorTema("filaImpar"))
        # en optimizacion los cambios se alternan con el color del encabezado
        for tabla in self.tablasOptimizacion.values():
            tabla.tag_configure("par", background=colorTema("filaPar"))
            tabla.tag_configure("impar", background=colorTema("tablaEncabezado"))

        self.manijaErrores.configure(fg_color=colorTema("manija"))
        self.visorSemantico.redibujar()   # el arbol tambien cambia de colores
        

if __name__ == "__main__":
    aplicacion = CompiladorInterfaz()
    aplicacion.mainloop()