# -*- coding: utf-8 -*-
"""
Analizador de espectro — RF Explorer 6G Combo + tinySA
Espectro en vivo, cascada, max hold, promedio, marcadores, presets que eligen
el equipo y la entrada, canales WiFi y bandas de radioaficionado, CSV/PNG.

Requisitos: pyserial, numpy, PySide6, pyqtgraph
Uso: python spectrum_analyzer.py
"""
import sys
import os
import time
import csv
import queue
import datetime
import threading

import numpy as np
import serial
import serial.tools.list_ports
from PySide6 import QtCore, QtGui, QtWidgets
import pyqtgraph as pg
import pyqtgraph.exporters

VERSION = "1.0"
FECHA = "noviembre 2026"
AUTOR = "TI3WTI — William Marín"
REPO = ""   # URL del repositorio en GitHub (se completa al publicarlo)

CARPETA = os.path.dirname(os.path.abspath(__file__))
AJUSTES = QtCore.QSettings(os.path.join(CARPETA, "ajustes.ini"), QtCore.QSettings.IniFormat)
IDIOMA = AJUSTES.value("idioma", "es")

EN = {
    # meses / versión
    "noviembre 2026": "November 2026",
    "Analizador de espectro": "Spectrum Analyzer",
    # conector
    "Sin equipo conectado": "No instrument connected",
    "RF Explorer → conector DERECHO  (WSUB3G, 15–2700 MHz)  ▶": "RF Explorer → RIGHT connector  (WSUB3G, 15–2700 MHz)  ▶",
    "◀  RF Explorer → conector IZQUIERDO  (6G, 4850–6100 MHz)": "◀  RF Explorer → LEFT connector  (6G, 4850–6100 MHz)",
    "tinySA → conector LOW (abajo)  0,1–350 MHz  ▼": "tinySA → LOW connector (bottom)  0.1–350 MHz  ▼",
    "tinySA → conector HIGH (arriba)  240–960 MHz  ▲": "tinySA → HIGH connector (top)  240–960 MHz  ▲",
    # estados
    "RF Explorer: no se pudo abrir {p}: {e}": "RF Explorer: could not open {p}: {e}",
    "[{p} no responde como RF Explorer]": "[{p} does not respond as an RF Explorer]",
    "RF Explorer en {p}": "RF Explorer on {p}",
    "RF Explorer desconectado": "RF Explorer disconnected",
    "RF Explorer: conexión perdida": "RF Explorer: connection lost",
    "tinySA: no se pudo abrir {p}: {e}": "tinySA: could not open {p}: {e}",
    "> barrido {a:.4f}–{b:.4f} MHz, {n} puntos": "> sweep {a:.4f}–{b:.4f} MHz, {n} points",
    "tinySA en {p}": "tinySA on {p}",
    "tinySA: conexión perdida": "tinySA: connection lost",
    "tinySA desconectado": "tinySA disconnected",
    # paneles
    "Conexión": "Connection", "Conectar": "Connect", "Desconectar": "Disconnect",
    "↻ Detectar y conectar equipos": "↻ Detect and connect instruments",
    "Busca el RF Explorer (chip CP210x) y el tinySA (STM32) en los puertos USB":
        "Looks for the RF Explorer (CP210x chip) and the tinySA (STM32) on the USB ports",
    "Equipo activo": "Active instrument", "En 15–960 MHz usar:": "For 15–960 MHz use:",
    "Equipo preferido por los presets cuando ambos cubren la banda":
        "Instrument used by presets when both cover the band",
    "Entrada (conector)": "Input (connector)",
    "◀ Izquierdo · 6G": "◀ Left · 6G", "Derecho · 3G ▶": "Right · 3G ▶",
    "◀ Izquierdo · {m}": "◀ Left · {m}", "Derecho · {x} ▶": "Right · {x} ▶",
    "▼ LOW · 0,1–350": "▼ LOW · 0.1–350",
    "Frecuencia (MHz)": "Frequency (MHz)", "Inicio": "Start", "Fin": "Stop", "Centro": "Center",
    "RBW kHz (tinySA)": "RBW kHz (tinySA)", "Puntos (tinySA)": "Points (tinySA)",
    "Rango entrada: —": "Input range: —",
    "Rango entrada: {a:g}–{b:g} MHz, span máx {c:g}": "Input range: {a:g}–{b:g} MHz, max span {c:g}",
    "Amplitud (dBm)": "Amplitude (dBm)", "Referencia": "Reference", "Piso": "Floor",
    "Corrección en software (atenuador / LNA externo)": "Software correction (external attenuator / LNA)",
    "Ajusta el eje Y a las trazas actuales (±5 dB)": "Fits the Y axis to the current traces (±5 dB)",
    "Y ref/piso": "Y ref/floor", "Vuelve a la escala Referencia/Piso": "Back to the Reference/Floor scale",
    "Aplicar al equipo": "Apply to instrument",
    "Trazas": "Traces", "En vivo": "Live", "Max hold": "Max hold", "Promedio": "Average",
    "Marcador de pico": "Peak marker", "Cascada": "Waterfall", "Canales WiFi": "WiFi channels",
    "Bandas radioafic.": "Ham bands", "Limpiar trazas": "Clear traces",
    "Pausar": "Pause", "Reanudar": "Resume",
    "Contraste cascada: +3 dB": "Waterfall contrast: +3 dB",
    "Contraste cascada: {v:+d} dB": "Waterfall contrast: {v:+d} dB",
    "Mueve el negro de la cascada respecto al piso de ruido.\nMás alto = fondo más oscuro; más bajo = se ve más ruido.":
        "Moves the waterfall black level relative to the noise floor.\nHigher = darker background; lower = more noise visible.",
    "Exportar": "Export", "Equipo": "Instrument",
    "Frecuencia": "Frequency", "Potencia": "Power", "Barridos atrás": "Sweeps ago",
    "Desconectado": "Disconnected", "Conectados: ": "Connected: ", "ninguno": "none",
    "Batería: ": "Battery: ", "RFE (crudo) {b}": "RFE (raw) {b}",
    "{r:.1f} barridos/s": "{r:.1f} sweeps/s",
    "\nPuntos: {n}\nRBW: {r} kHz\nPaso: {p:.1f} kHz": "\nPoints: {n}\nRBW: {r} kHz\nStep: {p:.1f} kHz",
    "\nΔ pico: {f:+.4f} MHz, {d:+.1f} dB": "\nΔ peak: {f:+.4f} MHz, {d:+.1f} dB",
    "Guardar CSV": "Save CSV", "Guardar PNG": "Save PNG",
    "[CSV guardado: {r}]": "[CSV saved: {r}]", "[PNG guardado: {r}]": "[PNG saved: {r}]",
    # registro
    "[No se detectó ningún equipo por su chip USB; elija el puerto a mano]":
        "[No instrument detected by its USB chip; choose the port manually]",
    "[Probando {n} en: {l}]": "[Trying {n} on: {l}]",
    "[{p} no es un {n}. No se encontró el {n} en otro puerto]": "[{p} is not a {n}. The {n} was not found on another port]",
    "[{p} no es un {n}; probando el siguiente puerto]": "[{p} is not a {n}; trying the next port]",
    "[{n}: no se pudo reconectar en {p}; use Conectar]": "[{n}: could not reconnect on {p}; use Connect]",
    "[{n}: reintentando conexión en {p} ({i}/20)]": "[{n}: retrying connection on {p} ({i}/20)]",
    "[{n} no está conectado]": "[{n} is not connected]",
    "> Cambio de entrada: {e}": "> Input change: {e}",
    "> RFE cambio a entrada {e}": "> RFE input change to {e}",
    "[Para {a:g}–{b:g} MHz hace falta {n} conectado]": "[{a:g}–{b:g} MHz needs {n} connected]",
    "el tinySA": "the tinySA", "el RF Explorer": "the RF Explorer",
    "el tinySA o el RF Explorer": "the tinySA or the RF Explorer",
    # presets
    "Radioafic. HF": "Ham HF", "Radioafic. VHF+": "Ham VHF+", "Otros": "Other",
    "HF completo 1,8–30": "Full HF 1.8–30", "1,25 m": "1.25 m",
    "2,4 GHz": "2.4 GHz", "AM comercial": "AM broadcast", "FM comercial": "FM broadcast",
    "Aviación VHF": "VHF airband", "Marina VHF": "VHF marine", "APRS 144,39": "APRS 144.39",
    "Celular 700–960": "Cellular 700–960", "Celular 1,7–2,2 G": "Cellular 1.7–2.2 G",
    # acerca de / idioma
    "Acerca de": "About", "Idioma": "Language",
    "Desarrollado por": "Developed by", "Versión": "Version",
    "Programa para ver y controlar desde la PC un RF Explorer y un tinySA.":
        "PC software to view and control an RF Explorer and a tinySA.",
    "El idioma se aplicará al reiniciar el programa. ¿Reiniciar ahora?":
        "The language will be applied when the program restarts. Restart now?",
    "Cambiar idioma": "Change language",
}


def T(texto):
    """Traduce al inglés si ese es el idioma elegido."""
    return EN.get(texto, texto) if IDIOMA == "en" else texto

CAPTURAS = os.path.join(CARPETA, "Capturas")

MODELOS = {
    0: "433M", 1: "868M", 2: "915M", 3: "WSUB1G", 4: "2.4G", 5: "WSUB3G",
    6: "6G", 10: "WSUB1G+", 11: "ProAudio", 12: "2.4G+", 13: "4G+",
    14: "6G+", 16: "MW5G3G", 17: "MW5G4G", 18: "MW5G5G", 60: "RFGen",
    255: "—",
}
MODOS = {0: "Analizador", 1: "Receptor RF", 2: "Generador", 3: "Tracking",
         4: "Sniffer", 5: "CW TX", 6: "Sweep freq", 7: "Sweep amp"}

# Rangos de cada entrada (MHz)
TSA_LOW = (0.1, 350.0)
TSA_HIGH = (240.0, 960.0)
RFE_3G = (15.0, 2700.0)
RFE_6G = (4850.0, 6100.0)

PRESETS = {
    "Radioafic. HF": [
        ("160 m", 1.800, 2.000), ("80 m", 3.500, 4.000), ("60 m", 5.330, 5.410),
        ("40 m", 7.000, 7.300), ("30 m", 10.100, 10.150), ("20 m", 14.000, 14.350),
        ("17 m", 18.068, 18.168), ("15 m", 21.000, 21.450), ("12 m", 24.890, 24.990),
        ("10 m", 28.000, 29.700), ("HF completo 1,8–30", 1.800, 30.000),
    ],
    "Radioafic. VHF+": [
        ("6 m", 50.000, 54.000), ("2 m", 144.000, 148.000), ("1,25 m", 222.000, 225.000),
        ("70 cm", 420.000, 450.000), ("33 cm", 902.000, 928.000), ("23 cm", 1240.000, 1300.000),
        ("13 cm", 2300.000, 2450.000), ("5 cm", 5650.000, 5925.000),
    ],
    "WiFi": [
        ("2,4 GHz", 2400.000, 2500.000), ("5 GHz UNII-1/2", 5150.000, 5350.000),
        ("5 GHz UNII-2e", 5470.000, 5725.000), ("5 GHz UNII-3", 5725.000, 5875.000),
    ],
    "Otros": [
        ("AM comercial", 0.530, 1.710), ("FM comercial", 88.000, 108.000),
        ("Aviación VHF", 118.000, 137.000), ("Marina VHF", 156.000, 163.000),
        ("Sat 2 m", 145.800, 146.000), ("Sat 70 cm", 435.000, 438.000),
        ("APRS 144,39", 144.334, 144.446), ("ISM 433", 433.050, 434.790),
        ("TV UHF", 470.000, 698.000), ("Celular 700–960", 700.000, 960.000),
        ("Celular 1,7–2,2 G", 1710.000, 2170.000), ("GPS L1", 1570.000, 1581.000),
        ("ADS-B 1090", 1085.000, 1095.000),
    ],
}
BANDAS_HAM = PRESETS["Radioafic. HF"][:-1] + PRESETS["Radioafic. VHF+"]


def info_conector(cfg):
    """Texto y color del indicador de conector según el equipo/entrada activa."""
    if not cfg:
        return T("Sin equipo conectado"), "#8a97a3"
    if cfg["dev"] == "rfe":
        if cfg["entrada"] == "exp":
            return T("RF Explorer → conector DERECHO  (WSUB3G, 15–2700 MHz)  ▶"), "#3ccf91"
        return T("◀  RF Explorer → conector IZQUIERDO  (6G, 4850–6100 MHz)"), "#f2c14e"
    if cfg["entrada"] == "low":
        return T("tinySA → conector LOW (abajo)  0,1–350 MHz  ▼"), "#ff8fd0"
    return T("tinySA → conector HIGH (arriba)  240–960 MHz  ▲"), "#c49bff"


# ===================================================================== RF Explorer
def trama(texto, extra=b""):
    cuerpo = texto.encode("ascii") + extra
    return b"#" + bytes([len(cuerpo) + 2]) + cuerpo


def trama_config(inicio_khz, fin_khz, top, bottom):
    txt = "C2-F:%07d,%07d,%04d,%04d" % (int(round(inicio_khz)), int(round(fin_khz)),
                                       int(top), int(bottom))
    return trama(txt)


class ParserRFE:
    def __init__(self):
        self.buf = bytearray()

    def alimentar(self, datos):
        self.buf.extend(datos)
        out = []
        while True:
            r = self._sig()
            if r is None:
                break
            if r is not False:
                out.append(r)
        return out

    @staticmethod
    def _fin_ok(b, pos):
        if len(b) < pos + 1:
            return None
        if b[pos] in (0x23, 0x24):
            return True
        if len(b) < pos + 2:
            return None
        return b[pos:pos + 2] == b"\r\n"

    def _sig(self):
        b = self.buf
        while b and b[0] in (0x0D, 0x0A):
            del b[0]
        if not b:
            return None
        if b[0] == 0x24:
            if len(b) < 2:
                return None
            t = b[1]
            if t == ord("S"):
                if len(b) < 3:
                    return None
                n = b[2]
                ok = self._fin_ok(b, 3 + n)
                if ok is None:
                    return None
                if ok:
                    d = np.frombuffer(bytes(b[3:3 + n]), dtype=np.uint8)
                    del b[:3 + n]
                    return ("SWEEP", -d.astype(np.float32) / 2.0)
                del b[0]
                return False
            if t == ord("z"):
                if len(b) < 4:
                    return None
                pendiente = False
                for n in ((b[2] << 8) | b[3], (b[3] << 8) | b[2]):
                    ok = self._fin_ok(b, 4 + n)
                    if ok is None:
                        pendiente = True
                        continue
                    if ok:
                        d = np.frombuffer(bytes(b[4:4 + n]), dtype=np.uint8)
                        del b[:4 + n]
                        return ("SWEEP", -d.astype(np.float32) / 2.0)
                if pendiente and len(b) < 70000:
                    return None
                del b[0]
                return False
        if b[0] not in (0x23, 0x24) and not b.startswith(b"RF Explorer"):
            i = min([x for x in (b.find(b"#"), b.find(b"$")) if x >= 0], default=-1)
            if i < 0:
                del b[:]
                return None
            del b[:i]
            return False
        idx = b.find(b"\r\n")
        if idx < 0:
            if len(b) > 4096:
                del b[:]
            return None
        linea = bytes(b[:idx]).decode("latin-1", errors="replace").strip()
        del b[:idx + 2]
        return ("TEXTO", linea)


def parse_config_rfe(txt):
    p = txt[6:].split(",")
    try:
        cfg = {
            "dev": "rfe",
            "inicio_mhz": int(p[0]) / 1000.0,
            "paso_hz": int(p[1]),
            "top": int(p[2]),
            "bottom": int(p[3]),
            "puntos": int(p[4]),
            "entrada": "exp" if p[5].strip() == "1" else "main",
            "modo": MODOS.get(int(p[6]), p[6]),
            "fmin_mhz": int(p[7]) / 1000.0,
            "fmax_mhz": int(p[8]) / 1000.0,
            "span_max_mhz": int(p[9]) / 1000.0,
            "rbw_khz": int(p[10]) if len(p) > 10 else 0,
        }
        cfg["fin_mhz"] = cfg["inicio_mhz"] + cfg["paso_hz"] * (cfg["puntos"] - 1) / 1e6
        return cfg
    except Exception:
        return None


class Equipo(QtCore.QObject):
    sig_config = QtCore.Signal(dict)
    sig_barrido = QtCore.Signal(str, object, object)
    sig_texto = QtCore.Signal(str, str)
    sig_estado = QtCore.Signal(str, bool, str)
    sig_bat = QtCore.Signal(str, str)
    sig_ident = QtCore.Signal(str)
    sig_noverif = QtCore.Signal(str, str)     # clave, puerto que no resultó ser el equipo
    NOMBRE = "?"
    CLAVE = "?"

    def __init__(self):
        super().__init__()
        self.ser = None
        self._hilo = None
        self._corre = False
        self.activo = False
        self.cfg = None
        self.verificado = False
        self.perdida = False      # True si la conexión se cayó sin que el usuario la cerrara
        self.puerto = None

    @property
    def conectado(self):
        return self.verificado and self.ser is not None and self.ser.is_open

    @property
    def ocupado(self):
        """Puerto abierto (conectado o verificando)."""
        return self.ser is not None

    def _texto(self, t):
        self.sig_texto.emit(self.CLAVE, t)


class RFExplorer(Equipo):
    NOMBRE = "RF Explorer"
    CLAVE = "rfe"

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()
        self.modelo_main = self.modelo_exp = self.firmware = self.serie = "?"

    def conectar(self, puerto):
        self.puerto = puerto
        self.verificado = False
        try:
            self.ser = serial.Serial(puerto, 500000, timeout=0.05, write_timeout=1)
        except Exception as e:
            self.ser = None
            self.sig_estado.emit(self.CLAVE, False, T("RF Explorer: no se pudo abrir {p}: {e}").format(p=puerto, e=e))
            return False
        self._corre = True
        self._hilo = threading.Thread(target=self._bucle, daemon=True)
        self._hilo.start()
        time.sleep(0.3)
        self.enviar(trama("C0"))
        time.sleep(0.1)
        self.enviar(trama("Cn"))
        QtCore.QTimer.singleShot(3000, self._verificar)
        return True

    def _verificar(self):
        if self.verificado or self.ser is None:
            return
        puerto = self.puerto
        self._cerrar_puerto()
        self.sig_texto.emit(self.CLAVE, T("[{p} no responde como RF Explorer]").format(p=puerto))
        self.sig_noverif.emit(self.CLAVE, puerto)

    def _cerrar_puerto(self):
        self._corre = False
        if self._hilo and self._hilo is not threading.current_thread():
            self._hilo.join(timeout=1)
        if self.ser:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.cfg = None
        self.verificado = False

    def desconectar(self):
        self.perdida = False
        era = self.verificado
        self._cerrar_puerto()
        if era:
            self.sig_estado.emit(self.CLAVE, False, T("RF Explorer desconectado"))

    def enviar(self, datos):
        if self.ser is None:
            return
        with self._lock:
            try:
                self.ser.write(datos)
            except Exception as e:
                self._texto(f"[error de escritura] {e}")

    def set_activo(self, activo):
        self.activo = activo
        if self.conectado:
            self.enviar(trama("C0") if activo else trama("CH"))

    def pausar(self, pausa):
        self.enviar(trama("CH") if pausa else trama("C0"))

    def configurar(self, ini, fin, top, bot):
        self.enviar(trama_config(ini * 1000, fin * 1000, top, bot))

    def cambiar_entrada(self, entrada):
        self.enviar(trama("CM", b"\x01" if entrada == "exp" else b"\x00"))
        QtCore.QTimer.singleShot(1200, lambda: self.enviar(trama("C0")))

    def _bucle(self):
        parser = ParserRFE()
        while self._corre:
            try:
                datos = self.ser.read(self.ser.in_waiting or 1)
            except Exception as e:
                self._texto(f"[error de lectura] {e}")
                self._corre = False
                try:
                    self.ser.close()
                except Exception:
                    pass
                self.ser = None
                if self.verificado:
                    self.verificado = False
                    self.perdida = True
                    self.sig_estado.emit(self.CLAVE, False, T("RF Explorer: conexión perdida"))
                break
            if not datos:
                continue
            for tipo, val in parser.alimentar(datos):
                if tipo == "SWEEP":
                    c = self.cfg
                    if c and len(val) == c["puntos"]:
                        fr = c["inicio_mhz"] + np.arange(c["puntos"]) * c["paso_hz"] / 1e6
                        self.sig_barrido.emit(self.CLAVE, fr, val)
                    continue
                if val.startswith("#C2-F:"):
                    cfg = parse_config_rfe(val)
                    if cfg:
                        self.cfg = cfg
                        self.sig_config.emit(cfg)
                elif val.startswith("#C2-M:"):
                    p = val[6:].split(",")
                    try:
                        self.modelo_main = MODELOS.get(int(p[0]), p[0])
                        self.modelo_exp = MODELOS.get(int(p[1]), p[1])
                        self.firmware = p[2]
                        if not self.verificado:
                            self.verificado = True
                            self.perdida = False
                            self.sig_estado.emit(self.CLAVE, True, T("RF Explorer en {p}").format(p=self.puerto))
                        self.sig_ident.emit(self.CLAVE)
                    except Exception:
                        pass
                elif val.startswith("#Sn"):
                    self.serie = val[3:]
                    self.sig_ident.emit(self.CLAVE)
                elif val.startswith("#BAT"):
                    self.sig_bat.emit(self.CLAVE, val[4:])
                self._texto(val)


# ===================================================================== tinySA
class TinySA(Equipo):
    NOMBRE = "tinySA"
    CLAVE = "tsa"
    PROMPT = b"ch> "

    def __init__(self):
        super().__init__()
        self.cola = queue.Queue()
        self.version = "?"
        self.ini = 88.0
        self.fin = 108.0
        self.puntos = 290
        self.rbw = "auto"
        self._usuario_cierra = False
        self.entrada = "low"
        self.pausado = False

    def conectar(self, puerto):
        self.puerto = puerto
        self.verificado = False
        self._usuario_cierra = False
        try:
            self.ser = serial.Serial(puerto, 115200, timeout=0.05, write_timeout=2)
        except Exception as e:
            self.ser = None
            self.sig_estado.emit(self.CLAVE, False, T("tinySA: no se pudo abrir {p}: {e}").format(p=puerto, e=e))
            return False
        self._corre = True
        self._hilo = threading.Thread(target=self._bucle, args=(puerto,), daemon=True)
        self._hilo.start()
        return True

    def desconectar(self):
        # el hilo devuelve el equipo a su barrido normal, cierra el puerto y avisa
        self._usuario_cierra = True
        self.perdida = False
        self._corre = False
        if self._hilo and self._hilo is not threading.current_thread():
            self._hilo.join(timeout=6)

    # --- llamadas desde la interfaz (se ejecutan en el hilo del equipo)
    def set_activo(self, activo):
        self.activo = activo

    def pausar(self, pausa):
        self.pausado = pausa

    def configurar(self, ini, fin, puntos=None, rbw=None, entrada=None):
        self.cola.put(("config", ini, fin, puntos, rbw, entrada))

    def cambiar_entrada(self, entrada):
        lo, hi = TSA_LOW if entrada == "low" else TSA_HIGH
        ini, fin = max(self.ini, lo), min(self.fin, hi)
        if fin - ini < 0.1:
            ini, fin = lo, hi
        self.configurar(ini, fin, entrada=entrada)

    # --- E/S
    def _leer_prompt(self, timeout, cortar=False):
        buf = bytearray()
        t0 = time.time()
        while time.time() - t0 < timeout:
            if cortar and not self._corre:
                break
            d = self.ser.read(self.ser.in_waiting or 1)
            if d:
                buf.extend(d)
                if buf.endswith(self.PROMPT):
                    break
        return bytes(buf)

    def _cmd(self, texto, timeout=3.0):
        self.ser.write((texto + "\r").encode("ascii"))
        crudo = self._leer_prompt(timeout)
        lin = [l.strip() for l in crudo.decode("latin-1", "replace").replace("\r", "").split("\n")]
        if lin and lin[0] == texto:
            lin = lin[1:]
        return [l for l in lin if l and l != "ch>"]

    def _scan(self):
        """Barrido con niveles calibrados por el propio tinySA (comando scan, salida 2)."""
        n = min(self.puntos, 290)
        a, b = int(round(self.ini * 1e6)), int(round(self.fin * 1e6))
        texto = f"scan {a} {b} {n} 2"
        self.ser.write((texto + "\r").encode())
        crudo = self._leer_prompt(10 + n * 0.2, cortar=True)
        niveles = []
        for l in crudo.decode("latin-1", "replace").replace("\r", "").split("\n"):
            l = l.strip()
            if not l or l == texto or l.startswith("ch>"):
                continue
            try:
                niveles.append(float(l.split()[0]))
            except ValueError:
                pass
        if len(niveles) != n:
            return None
        return np.array(niveles, dtype=np.float32)

    def _emitir_config(self):
        lo, hi = TSA_LOW if self.entrada == "low" else TSA_HIGH
        self.cfg = {
            "dev": "tsa", "inicio_mhz": self.ini, "fin_mhz": self.fin,
            "puntos": self.puntos, "rbw_khz": self.rbw, "entrada": self.entrada,
            "fmin_mhz": lo, "fmax_mhz": hi, "span_max_mhz": hi - lo,
            "paso_hz": (self.fin - self.ini) * 1e6 / max(self.puntos - 1, 1),
            "modo": "Analizador",
        }
        self.sig_config.emit(dict(self.cfg))

    def _aplicar(self, ini, fin, puntos, rbw, entrada):
        if entrada is None:
            if fin <= TSA_LOW[1]:
                entrada = "low"
            elif ini >= TSA_HIGH[0]:
                entrada = "high"
            else:
                entrada = "low" if (TSA_LOW[1] - ini) >= (fin - TSA_HIGH[0]) else "high"
        lo, hi = TSA_LOW if entrada == "low" else TSA_HIGH
        ini, fin = max(ini, lo), min(fin, hi)
        if fin <= ini:
            ini, fin = lo, hi
        if entrada != self.entrada:
            self._cmd(f"mode {entrada} input", 3)
            self._texto(f"> mode {entrada} input")
            time.sleep(0.3)
        self.entrada = entrada
        self.ini, self.fin = ini, fin
        if puntos:
            self.puntos = min(int(puntos), 290)
        if rbw is not None and str(rbw) != str(self.rbw):
            self.rbw = rbw
            self._cmd(f"rbw {rbw}", 3)
            self._texto(f"> rbw {rbw}")
        self._texto(T("> barrido {a:.4f}–{b:.4f} MHz, {n} puntos").format(a=ini, b=fin, n=self.puntos))
        self._emitir_config()

    def _bucle(self, puerto):
        try:
            self.ser.write(b"\r")
            self._leer_prompt(1.5)
            v = self._cmd("version", 3)
            self.version = v[0] if v else "?"
            if not self.version.lower().startswith("tinysa"):
                raise RuntimeError(f"respuesta inesperada: {self.version!r}")
            self.verificado = True
            self.perdida = False
            self.sig_estado.emit(self.CLAVE, True, T("tinySA en {p}").format(p=puerto))
            self.sig_ident.emit(self.CLAVE)
            self._texto(self.version)
            sw = self._cmd("sweep", 3)
            try:
                p = sw[0].split()
                self.ini, self.fin = max(float(p[0]) / 1e6, 0.1), float(p[1]) / 1e6
            except Exception:
                pass
            self.entrada = "low" if self.fin <= TSA_LOW[1] else "high"
            self._cmd(f"mode {self.entrada} input", 3)
            self._cmd(f"rbw {self.rbw}", 3)
            self._cmd("pause", 2)
            self._emitir_config()
        except Exception as e:
            self._texto(f"[tinySA] {e}")
            self._cerrar()
            self.sig_noverif.emit(self.CLAVE, puerto)
            return

        t_bat = 0
        while self._corre:
            try:
                while True:
                    try:
                        item = self.cola.get_nowait()
                    except queue.Empty:
                        break
                    if item[0] == "config":
                        self._aplicar(*item[1:])
                if time.time() - t_bat > 20:
                    t_bat = time.time()
                    r = self._cmd("vbat", 2)
                    if r:
                        self.sig_bat.emit(self.CLAVE, r[0])
                if self.activo and not self.pausado:
                    niveles = self._scan()
                    if niveles is not None and self._corre:
                        fr = np.linspace(self.ini, self.fin, len(niveles))
                        self.sig_barrido.emit(self.CLAVE, fr, niveles)
                else:
                    time.sleep(0.1)
            except Exception as e:
                self._texto(f"[tinySA error] {e}")
                if not self._usuario_cierra:
                    self.perdida = True
                break
        # devolver el equipo a su barrido normal en pantalla
        try:
            time.sleep(0.2)
            self._leer_prompt(1.0)
            self.ser.reset_input_buffer()
            self._cmd(f"sweep {int(self.ini * 1e6)} {int(self.fin * 1e6)}", 2)
            self._cmd("resume", 2)
        except Exception:
            pass
        self._cerrar()
        self.sig_estado.emit(self.CLAVE, False,
                             T("tinySA: conexión perdida") if self.perdida else T("tinySA desconectado"))

    def _cerrar(self):
        self._corre = False
        self.verificado = False
        try:
            if self.ser:
                self.ser.close()
        except Exception:
            pass
        self.ser = None
        self.cfg = None


# ===================================================================== ventana
class Ventana(QtWidgets.QMainWindow):
    PROF_CASCADA = 200

    def __init__(self):
        super().__init__()
        self.setWindowTitle(T("Analizador de espectro") + f" — RF Explorer + tinySA  ·  V{VERSION}  ({T(FECHA)})")
        self.resize(1450, 900)
        pg.setConfigOptions(antialias=False, background="#101418", foreground="#d0d6dc")

        self.eq = {"rfe": RFExplorer(), "tsa": TinySA()}
        for e in self.eq.values():
            e.sig_config.connect(self.on_config)
            e.sig_barrido.connect(self.on_barrido)
            e.sig_texto.connect(self.on_texto)
            e.sig_estado.connect(self.on_estado)
            e.sig_bat.connect(self.on_bat)
            e.sig_ident.connect(lambda _k: self._actualizar_controles())
            e.sig_noverif.connect(self.on_noverif)

        self.activo = "rfe"
        self.freqs = None
        self.ultimo = None
        self.maxhold = None
        self.prom = None
        self.n_prom = 0
        self.cascada = None
        self.pausado = False
        self.piso_casc = None
        self.pendiente = None
        self.t_barridos = []
        self.bat = {"rfe": "", "tsa": ""}
        self._overlays = []
        self.escala = {"rfe": None, "tsa": (-20, -110)}   # (referencia, piso) por equipo
        self.candidatos = {"rfe": [], "tsa": []}
        self.reintentos = {"rfe": 0, "tsa": 0}
        self.t_reco = QtCore.QTimer(self)
        self.t_reco.timeout.connect(self._reconectar)
        self.t_reco.start(3000)

        self._construir_ui()
        self._refrescar_puertos()

        self.t_ui = QtCore.QTimer(self)
        self.t_ui.timeout.connect(self._tick)
        self.t_ui.start(500)

    @property
    def cfg(self):
        return self.eq[self.activo].cfg

    # ------------------------------------------------------------ UI
    def _construir_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        lay = QtWidgets.QHBoxLayout(central)

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(355)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        panel = QtWidgets.QWidget()
        scroll.setWidget(panel)
        pl = QtWidgets.QVBoxLayout(panel)

        # Conexión
        g = QtWidgets.QGroupBox(T("Conexión"))
        f = QtWidgets.QGridLayout(g)
        self.cb_p = {}
        self.bt_c = {}
        for fila, (k, nombre) in enumerate((("rfe", "RF Explorer"), ("tsa", "tinySA"))):
            self.cb_p[k] = QtWidgets.QComboBox()
            self.cb_p[k].setMinimumWidth(120)
            self.bt_c[k] = QtWidgets.QPushButton(T("Conectar"))
            self.bt_c[k].clicked.connect(lambda _=False, k=k: self._toggle_con(k))
            f.addWidget(QtWidgets.QLabel(nombre), fila, 0)
            f.addWidget(self.cb_p[k], fila, 1)
            f.addWidget(self.bt_c[k], fila, 2)
        bt_det = QtWidgets.QPushButton(T("↻ Detectar y conectar equipos"))
        bt_det.setToolTip(T("Busca el RF Explorer (chip CP210x) y el tinySA (STM32) en los puertos USB"))
        bt_det.clicked.connect(self._detectar_y_conectar)
        f.addWidget(bt_det, 2, 0, 1, 3)
        pl.addWidget(g)

        # Equipo activo
        g = QtWidgets.QGroupBox(T("Equipo activo"))
        f = QtWidgets.QGridLayout(g)
        self.bt_eq = {}
        self.grp_eq = QtWidgets.QButtonGroup(self)
        for col, (k, nombre) in enumerate((("rfe", "RF Explorer"), ("tsa", "tinySA"))):
            b = QtWidgets.QPushButton(nombre)
            b.setCheckable(True)
            b.setObjectName("sel")
            b.setMinimumHeight(30)
            b.clicked.connect(lambda _=False, k=k: self._activar(k))
            self.grp_eq.addButton(b)
            self.bt_eq[k] = b
            f.addWidget(b, 0, col)
        self.bt_eq["rfe"].setChecked(True)
        f.addWidget(QtWidgets.QLabel(T("En 15–960 MHz usar:")), 1, 0)
        self.cb_pref = QtWidgets.QComboBox()
        self.cb_pref.addItems(["tinySA", "RF Explorer"])
        self.cb_pref.setToolTip(T("Equipo preferido por los presets cuando ambos cubren la banda"))
        f.addWidget(self.cb_pref, 1, 1)
        pl.addWidget(g)

        # Entrada / conector
        g = QtWidgets.QGroupBox(T("Entrada (conector)"))
        f = QtWidgets.QHBoxLayout(g)
        self.bt_ent_a = QtWidgets.QPushButton(T("◀ Izquierdo · 6G"))
        self.bt_ent_b = QtWidgets.QPushButton(T("Derecho · 3G ▶"))
        self.grp_ent = QtWidgets.QButtonGroup(self)
        for b in (self.bt_ent_a, self.bt_ent_b):
            b.setCheckable(True)
            b.setObjectName("sel")
            b.setMinimumHeight(34)
            self.grp_ent.addButton(b)
            f.addWidget(b)
        self.bt_ent_a.clicked.connect(lambda: self._entrada(0))
        self.bt_ent_b.clicked.connect(lambda: self._entrada(1))
        pl.addWidget(g)

        # Frecuencia
        g = QtWidgets.QGroupBox(T("Frecuencia (MHz)"))
        f = QtWidgets.QGridLayout(g)

        def spin():
            s = QtWidgets.QDoubleSpinBox()
            s.setRange(0, 7000)
            s.setDecimals(4)
            s.setKeyboardTracking(False)
            return s

        self.sp_ini, self.sp_fin, self.sp_cen, self.sp_span = spin(), spin(), spin(), spin()
        self.sp_cen.editingFinished.connect(self._cen_span_a_ini_fin)
        self.sp_span.editingFinished.connect(self._cen_span_a_ini_fin)
        self.sp_ini.editingFinished.connect(self._ini_fin_a_cen_span)
        self.sp_fin.editingFinished.connect(self._ini_fin_a_cen_span)
        for r, (t, w) in enumerate((("Inicio", self.sp_ini), ("Fin", self.sp_fin),
                                    ("Centro", self.sp_cen), ("Span", self.sp_span))):
            f.addWidget(QtWidgets.QLabel(T(t)), r, 0)
            f.addWidget(w, r, 1)
        self.cb_rbw = QtWidgets.QComboBox()
        self.cb_rbw.addItems(["auto", "3", "10", "30", "100", "300", "600"])
        self.cb_pts = QtWidgets.QComboBox()
        self.cb_pts.addItems(["51", "101", "145", "201", "290"])
        self.cb_pts.setCurrentText("290")
        self.lb_rbw = QtWidgets.QLabel(T("RBW kHz (tinySA)"))
        self.lb_pts = QtWidgets.QLabel(T("Puntos (tinySA)"))
        f.addWidget(self.lb_rbw, 4, 0)
        f.addWidget(self.cb_rbw, 4, 1)
        f.addWidget(self.lb_pts, 5, 0)
        f.addWidget(self.cb_pts, 5, 1)
        self.lb_rango = QtWidgets.QLabel(T("Rango entrada: —"))
        self.lb_rango.setStyleSheet("color:#8a97a3")
        f.addWidget(self.lb_rango, 6, 0, 1, 2)
        pl.addWidget(g)

        # Amplitud
        g = QtWidgets.QGroupBox(T("Amplitud (dBm)"))
        f = QtWidgets.QGridLayout(g)
        self.sp_top = QtWidgets.QSpinBox()
        self.sp_top.setRange(-110, 35)
        self.sp_top.setValue(-30)
        self.sp_bot = QtWidgets.QSpinBox()
        self.sp_bot.setRange(-130, 0)
        self.sp_bot.setValue(-120)
        self.sp_off = QtWidgets.QDoubleSpinBox()
        self.sp_off.setRange(-60, 60)
        self.sp_off.setDecimals(1)
        self.sp_off.setToolTip(T("Corrección en software (atenuador / LNA externo)"))
        f.addWidget(QtWidgets.QLabel(T("Referencia")), 0, 0)
        f.addWidget(self.sp_top, 0, 1)
        f.addWidget(QtWidgets.QLabel(T("Piso")), 1, 0)
        f.addWidget(self.sp_bot, 1, 1)
        f.addWidget(QtWidgets.QLabel(T("Offset (SW)")), 2, 0)
        f.addWidget(self.sp_off, 2, 1)
        bt_auto = QtWidgets.QPushButton(T("Auto Y"))
        bt_auto.setToolTip(T("Ajusta el eje Y a las trazas actuales (±5 dB)"))
        bt_auto.clicked.connect(self._auto_y)
        bt_rest = QtWidgets.QPushButton(T("Y ref/piso"))
        bt_rest.setToolTip(T("Vuelve a la escala Referencia/Piso"))
        bt_rest.clicked.connect(self._rango_y)
        f.addWidget(bt_auto, 3, 0)
        f.addWidget(bt_rest, 3, 1)
        bt_apl = QtWidgets.QPushButton(T("Aplicar al equipo"))
        bt_apl.clicked.connect(self._aplicar)
        f.addWidget(bt_apl, 4, 0, 1, 2)
        pl.addWidget(g)

        # Trazas
        g = QtWidgets.QGroupBox(T("Trazas"))
        f = QtWidgets.QGridLayout(g)
        self.ck_vivo = QtWidgets.QCheckBox(T("En vivo"))
        self.ck_vivo.setChecked(True)
        self.ck_max = QtWidgets.QCheckBox(T("Max hold"))
        self.ck_max.setChecked(True)
        self.ck_prom = QtWidgets.QCheckBox(T("Promedio"))
        self.sp_nprom = QtWidgets.QSpinBox()
        self.sp_nprom.setRange(2, 200)
        self.sp_nprom.setValue(10)
        self.ck_pico = QtWidgets.QCheckBox(T("Marcador de pico"))
        self.ck_pico.setChecked(True)
        self.ck_casc = QtWidgets.QCheckBox(T("Cascada"))
        self.ck_casc.setChecked(True)
        self.ck_casc.toggled.connect(lambda v: self.pw_casc.setVisible(v))
        self.ck_wifi = QtWidgets.QCheckBox(T("Canales WiFi"))
        self.ck_wifi.setChecked(True)
        self.ck_ham = QtWidgets.QCheckBox(T("Bandas radioafic."))
        self.ck_ham.setChecked(True)
        self.ck_wifi.toggled.connect(self._dibujar_overlays)
        self.ck_ham.toggled.connect(self._dibujar_overlays)
        bt_lim = QtWidgets.QPushButton(T("Limpiar trazas"))
        bt_lim.clicked.connect(lambda: self._limpiar())
        self.bt_pausa = QtWidgets.QPushButton(T("Pausar"))
        self.bt_pausa.clicked.connect(self._pausa)
        for (w, r, c) in ((self.ck_vivo, 0, 0), (self.ck_max, 0, 1), (self.ck_prom, 1, 0),
                          (self.sp_nprom, 1, 1), (self.ck_pico, 2, 0), (self.ck_casc, 2, 1),
                          (self.ck_wifi, 3, 0), (self.ck_ham, 3, 1), (bt_lim, 4, 0),
                          (self.bt_pausa, 4, 1)):
            f.addWidget(w, r, c)
        self.lb_contraste = QtWidgets.QLabel(T("Contraste cascada: +3 dB"))
        self.sl_contraste = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.sl_contraste.setRange(-20, 20)
        self.sl_contraste.setValue(3)
        self.sl_contraste.setToolTip(T("Mueve el negro de la cascada respecto al piso de ruido.\n"
                                       "Más alto = fondo más oscuro; más bajo = se ve más ruido."))
        self.sl_contraste.valueChanged.connect(
            lambda v: self.lb_contraste.setText(T("Contraste cascada: {v:+d} dB").format(v=v)))
        f.addWidget(self.lb_contraste, 5, 0, 1, 2)
        f.addWidget(self.sl_contraste, 6, 0, 1, 2)
        pl.addWidget(g)

        # Exportar
        g = QtWidgets.QGroupBox(T("Exportar"))
        f = QtWidgets.QHBoxLayout(g)
        bt_csv = QtWidgets.QPushButton(T("CSV"))
        bt_csv.clicked.connect(self._exportar_csv)
        bt_png = QtWidgets.QPushButton(T("PNG"))
        bt_png.clicked.connect(self._exportar_png)
        f.addWidget(bt_csv)
        f.addWidget(bt_png)
        pl.addWidget(g)

        # Info
        g = QtWidgets.QGroupBox(T("Equipo"))
        f = QtWidgets.QVBoxLayout(g)
        self.lb_info = QtWidgets.QLabel(T("—"))
        self.lb_info.setWordWrap(True)
        self.lb_info.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        f.addWidget(self.lb_info)
        pl.addWidget(g)

        g = QtWidgets.QGroupBox(T("Acerca de"))
        f = QtWidgets.QGridLayout(g)
        lb = QtWidgets.QLabel(f"<b>Spectrum Analyzer V{VERSION}</b><br>{T(FECHA)}<br>"
                              f"{T('Desarrollado por')} <b>{AUTOR}</b>")
        lb.setWordWrap(True)
        f.addWidget(lb, 0, 0, 1, 2)
        bt_acerca = QtWidgets.QPushButton(T("Acerca de") + "…")
        bt_acerca.clicked.connect(self._acerca)
        f.addWidget(bt_acerca, 1, 0, 1, 2)
        f.addWidget(QtWidgets.QLabel(T("Idioma")), 2, 0)
        self.cb_idioma = QtWidgets.QComboBox()
        self.cb_idioma.addItem("Español", "es")
        self.cb_idioma.addItem("English", "en")
        self.cb_idioma.setCurrentIndex(0 if IDIOMA == "es" else 1)
        self.cb_idioma.activated.connect(self._cambiar_idioma)
        f.addWidget(self.cb_idioma, 2, 1)
        pl.addWidget(g)
        pl.addStretch(1)
        lay.addWidget(scroll)

        # ---------------- gráficos
        der = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        arriba = QtWidgets.QWidget()
        al = QtWidgets.QVBoxLayout(arriba)
        al.setContentsMargins(0, 0, 0, 0)
        al.setSpacing(4)

        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        for grupo, lista in PRESETS.items():
            w = QtWidgets.QWidget()
            hl = QtWidgets.QHBoxLayout(w)
            hl.setContentsMargins(4, 4, 4, 4)
            hl.setSpacing(4)
            for nombre, ini, fin in lista:
                b = QtWidgets.QPushButton(T(nombre))
                b.setToolTip(f"{ini:g} – {fin:g} MHz")
                b.clicked.connect(lambda _=False, a=ini, z=fin: self._ir_a(a, z))
                hl.addWidget(b)
            hl.addStretch(1)
            self.tabs.addTab(w, T(grupo))
        self.lb_conector = QtWidgets.QLabel(T("Sin equipo conectado"))
        self.tabs.setCornerWidget(self.lb_conector, QtCore.Qt.TopRightCorner)
        al.addWidget(self.tabs)

        self.pw = pg.PlotWidget()
        self.pw.showGrid(x=True, y=True, alpha=0.25)
        self.pw.setLabel("bottom", T("Frecuencia"), units="MHz")
        self.pw.setLabel("left", T("Potencia"), units="dBm")
        self.pw.getAxis("bottom").enableAutoSIPrefix(False)
        self.pw.getAxis("left").enableAutoSIPrefix(False)
        self.pw.setMouseEnabled(x=False, y=True)
        self.pw.setMenuEnabled(False)
        self.pw.hideButtons()
        self.pw.addLegend(offset=(10, 10))
        self.c_vivo = self.pw.plot(pen=pg.mkPen("#f2c14e", width=1.4), name=T("En vivo"))
        self.c_max = self.pw.plot(pen=pg.mkPen("#e5484d", width=1), name=T("Max hold"))
        self.c_prom = self.pw.plot(pen=pg.mkPen("#3ccf91", width=1.2), name=T("Promedio"))
        self.pico_pt = pg.ScatterPlotItem(size=10, brush=pg.mkBrush("#ffffff"),
                                          pen=pg.mkPen("#000"), symbol="t")
        self.pw.addItem(self.pico_pt, ignoreBounds=True)
        self.pico_tx = pg.TextItem(color="#ffffff", anchor=(0.5, 1.4))
        self.pw.addItem(self.pico_tx, ignoreBounds=True)
        self.mk_linea = pg.InfiniteLine(angle=90, movable=True,
                                        pen=pg.mkPen("#4ea1ff", width=1, style=QtCore.Qt.DashLine))
        self.mk_linea.setVisible(False)
        self.mk_linea.sigPositionChanged.connect(self._actualizar_marcador)
        self.pw.addItem(self.mk_linea, ignoreBounds=True)
        self.mk_tx = pg.TextItem(color="#4ea1ff", anchor=(0, 1))
        self.pw.addItem(self.mk_tx, ignoreBounds=True)
        self.cursor_tx = pg.TextItem(color="#8a97a3", anchor=(1, 0))
        self.pw.addItem(self.cursor_tx, ignoreBounds=True)
        self.pw.scene().sigMouseClicked.connect(self._click)
        self.pw.scene().sigMouseMoved.connect(self._mov)
        al.addWidget(self.pw, 1)
        der.addWidget(arriba)

        self.pw_casc = pg.PlotWidget()
        self.pw_casc.setLabel("bottom", T("Frecuencia"), units="MHz")
        self.pw_casc.getAxis("bottom").enableAutoSIPrefix(False)
        self.pw_casc.setLabel("left", T("Barridos atrás"))
        self.pw_casc.setMouseEnabled(x=False, y=False)
        self.pw_casc.invertY(True)
        self.pw_casc.setMenuEnabled(False)
        self.pw_casc.hideButtons()
        self.img = pg.ImageItem()
        self.img.setLookupTable(pg.colormap.get("inferno").getLookupTable(nPts=256))
        self.pw_casc.addItem(self.img)
        self.pw_casc.setXLink(self.pw)
        der.addWidget(self.pw_casc)

        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(500)
        self.log.setFont(QtGui.QFont("Consolas", 9))
        der.addWidget(self.log)
        der.setSizes([520, 250, 90])
        lay.addWidget(der, 1)

        self.lb_estado = QtWidgets.QLabel(T("Desconectado"))
        self.lb_tasa = QtWidgets.QLabel(T(""))
        self.lb_bat = QtWidgets.QLabel(T(""))
        sb = self.statusBar()
        sb.addWidget(self.lb_estado, 1)
        sb.addPermanentWidget(self.lb_bat)
        sb.addPermanentWidget(self.lb_tasa)

        self.setStyleSheet("""
            QWidget { background:#161b21; color:#d0d6dc; font-size:10pt; }
            QGroupBox { border:1px solid #2a323b; border-radius:6px; margin-top:10px; padding-top:6px; }
            QGroupBox::title { subcontrol-origin: margin; left:8px; color:#8fb8ff; }
            QPushButton { background:#24303c; border:1px solid #34414f; border-radius:4px; padding:4px 8px; }
            QPushButton:hover { background:#2f3e4d; }
            QPushButton:disabled { color:#4b5560; }
            QPushButton#sel { color:#6f7c88; background:#1a2027; }
            QPushButton#sel:checked { color:#ffffff; background:#2f6fd6; border:1px solid #6fa8ff;
                                      font-weight:bold; }
            QTabWidget::pane { border:1px solid #2a323b; border-radius:4px; }
            QTabBar::tab { background:#1c232b; padding:4px 12px; border:1px solid #2a323b;
                           border-bottom:none; border-top-left-radius:4px; border-top-right-radius:4px; }
            QTabBar::tab:selected { background:#24303c; color:#8fb8ff; }
            QComboBox, QSpinBox, QDoubleSpinBox, QPlainTextEdit {
                background:#0f1317; border:1px solid #2a323b; border-radius:3px; padding:2px; }
            QScrollArea { border:none; }
        """)
        self._actualizar_controles()

    # ------------------------------------------------------- conexión
    def _refrescar_puertos(self):
        puertos = list(serial.tools.list_ports.comports())
        for k, cb in self.cb_p.items():
            actual = cb.currentData()
            cb.clear()
            for p in puertos:
                cb.addItem(f"{p.device}  {(p.description or '')[:22]}", p.device)
            defecto = "COM4" if k == "rfe" else "COM6"
            if cb.findData(defecto) < 0 and cb.count() == 0:
                cb.addItem(defecto, defecto)
            i = cb.findData(actual or defecto)
            if i >= 0:
                cb.setCurrentIndex(i)
        return puertos

    def _detectar(self):
        """Lista de puertos candidatos por tipo de chip USB."""
        puertos = self._refrescar_puertos()
        cand = {"rfe": [], "tsa": []}
        for p in puertos:
            if p.vid == 0x10C4:
                cand["rfe"].append(p.device)
            elif (p.vid, p.pid) in ((0x0483, 0x5740), (0x1781, 0x0A44)):
                cand["tsa"].append(p.device)
        return cand

    def _detectar_y_conectar(self):
        cand = self._detectar()
        if not cand["rfe"] and not cand["tsa"]:
            self._log(T("[No se detectó ningún equipo por su chip USB; elija el puerto a mano]"))
        for k in ("rfe", "tsa"):
            if self.eq[k].conectado or self.eq[k].ocupado:
                continue
            self.candidatos[k] = list(cand[k])
            if cand[k]:
                self._log(T("[Probando {n} en: {l}]").format(n=self.eq[k].NOMBRE, l=", ".join(cand[k])))
                self._probar_siguiente(k)

    def _probar_siguiente(self, k):
        if not self.candidatos[k]:
            return False
        puerto = self.candidatos[k].pop(0)
        i = self.cb_p[k].findData(puerto)
        if i >= 0:
            self.cb_p[k].setCurrentIndex(i)
        self.eq[k].conectar(puerto)
        return True

    def on_noverif(self, k, puerto):
        nombre = self.eq[k].NOMBRE
        if self.eq[k].perdida:
            return      # reintento de reconexión fallido; el temporizador seguirá probando
        if not self._probar_siguiente(k):
            self._log(T("[{p} no es un {n}. No se encontró el {n} en otro puerto]").format(p=puerto, n=nombre))
            self.bt_c[k].setText(T("Conectar"))
        else:
            self._log(T("[{p} no es un {n}; probando el siguiente puerto]").format(p=puerto, n=nombre))

    def _reconectar(self):
        for k, e in self.eq.items():
            if not e.perdida or e.conectado or e.ocupado:
                if e.conectado:
                    self.reintentos[k] = 0
                continue
            if self.reintentos[k] >= 20:
                e.perdida = False
                self._log(T("[{n}: no se pudo reconectar en {p}; use Conectar]").format(n=e.NOMBRE, p=e.puerto))
                continue
            self.reintentos[k] += 1
            self._log(T("[{n}: reintentando conexión en {p} ({i}/20)]").format(n=e.NOMBRE, p=e.puerto, i=self.reintentos[k]))
            self._refrescar_puertos()
            e.conectar(e.puerto)

    def _toggle_con(self, k):
        e = self.eq[k]
        if e.conectado or e.ocupado:
            e.desconectar()
            e.perdida = False
            self.bt_c[k].setText(T("Conectar"))
        else:
            self.candidatos[k] = []
            self.reintentos[k] = 0
            e.conectar(self.cb_p[k].currentData())

    def on_estado(self, k, ok, msg):
        self.bt_c[k].setText(T("Desconectar") if ok else T("Conectar"))
        self._log(f"[{msg}]")
        conectados = [x for x in self.eq if self.eq[x].conectado]
        self.lb_estado.setText(T("Conectados: ") + (", ".join(self.eq[x].NOMBRE for x in conectados)
                                                    if conectados else T("ninguno")))
        if ok:
            if not self.eq[self.activo].conectado or self.activo == k:
                self._activar(k)
            else:
                self.eq[k].set_activo(False)
        elif k == self.activo and conectados:
            self._activar(conectados[0])
        else:
            self._actualizar_controles()

    def _activar(self, k):
        if not self.eq[k].conectado:
            self._log(T("[{n} no está conectado]").format(n=self.eq[k].NOMBRE))
            self.bt_eq[self.activo].setChecked(True)
            return
        cambio = k != self.activo
        if cambio:
            self.escala[self.activo] = (self.sp_top.value(), self.sp_bot.value())
            if self.escala.get(k):
                self.sp_top.setValue(self.escala[k][0])
                self.sp_bot.setValue(self.escala[k][1])
        self.activo = k
        self.bt_eq[k].setChecked(True)
        for x, e in self.eq.items():
            if e.conectado:
                e.set_activo(x == k)
        if cambio:
            self._limpiar(total=True)
        if self.cfg:
            self.on_config(self.cfg)
        self._actualizar_controles()

    def _actualizar_controles(self):
        es_tsa = self.activo == "tsa"
        for w in (self.cb_rbw, self.cb_pts, self.lb_rbw, self.lb_pts):
            w.setEnabled(es_tsa)
        rfe = self.eq["rfe"]
        if es_tsa:
            self.bt_ent_a.setText(T("▼ LOW · 0,1–350"))
            self.bt_ent_b.setText(T("▲ HIGH · 240–960"))
        else:
            m = rfe.modelo_main if rfe.modelo_main != "?" else "6G"
            x = rfe.modelo_exp if rfe.modelo_exp != "?" else "3G"
            self.bt_ent_a.setText(T("◀ Izquierdo · {m}").format(m=m))
            self.bt_ent_b.setText(T("Derecho · {x} ▶").format(x=x))
        c = self.cfg
        if c:
            seg = c["entrada"] in ("low", "main")
            self.bt_ent_a.setChecked(seg)
            self.bt_ent_b.setChecked(not seg)
        txt, col = info_conector(c)
        self.lb_conector.setText("  " + txt + "  ")
        self.lb_conector.setStyleSheet(f"font-size:12pt; font-weight:bold; padding:2px 10px; color:{col};")
        self._info()

    def _entrada(self, idx):
        e = self.eq[self.activo]
        if not e.conectado or not self.cfg:
            self._actualizar_controles()
            return
        if self.activo == "rfe":
            ent = "main" if idx == 0 else "exp"
        else:
            ent = "low" if idx == 0 else "high"
        if ent == self.cfg["entrada"]:
            return
        self._log(T("> Cambio de entrada: {e}").format(e=ent))
        e.cambiar_entrada(ent)

    def on_bat(self, k, txt):
        self.bat[k] = txt
        partes = []
        if self.bat["tsa"]:
            try:
                mv = int(self.bat["tsa"].split()[0])
                partes.append(f"tinySA {mv / 1000:.2f} V")
            except Exception:
                partes.append(f"tinySA {self.bat['tsa']}")
        if self.bat["rfe"]:
            partes.append(T("RFE (crudo) {b}").format(b=self.bat["rfe"]))
        self.lb_bat.setText(T("Batería: ") + "   ".join(partes) + "   ")

    def on_texto(self, k, txt):
        self._log(("RFE  " if k == "rfe" else "TSA  ") + txt)

    def _log(self, txt):
        self.log.appendPlainText(f"{datetime.datetime.now():%H:%M:%S}  {txt}")

    def _info(self):
        c = self.cfg
        if self.activo == "rfe":
            r = self.eq["rfe"]
            t = (f"RF Explorer {r.modelo_main} + {r.modelo_exp}\n"
                 f"Firmware: {r.firmware}\nS/N: {r.serie}")
        else:
            t = f"tinySA\n{self.eq['tsa'].version}"
        if c:
            t += T("\nPuntos: {n}\nRBW: {r} kHz\nPaso: {p:.1f} kHz").format(
                n=c["puntos"], r=c["rbw_khz"], p=c["paso_hz"] / 1000)
        self.lb_info.setText(t)

    # ---------------------------------------------------------- config
    def on_config(self, cfg):
        k = cfg["dev"]
        if self.pendiente and self.pendiente[0] == k:
            _, ini, fin = self.pendiente
            if cfg["fmin_mhz"] <= ini and fin <= cfg["fmax_mhz"]:
                self.pendiente = None
                self._enviar_config(ini, fin, k)
        if k != self.activo:
            return
        for w in (self.sp_ini, self.sp_fin, self.sp_cen, self.sp_span):
            w.blockSignals(True)
        for w in (self.sp_ini, self.sp_fin, self.sp_cen):
            w.setRange(cfg["fmin_mhz"], cfg["fmax_mhz"])
        self.sp_span.setRange(0.01, cfg["span_max_mhz"])
        self.sp_ini.setValue(cfg["inicio_mhz"])
        self.sp_fin.setValue(cfg["fin_mhz"])
        self.sp_cen.setValue((cfg["inicio_mhz"] + cfg["fin_mhz"]) / 2)
        self.sp_span.setValue(cfg["fin_mhz"] - cfg["inicio_mhz"])
        for w in (self.sp_ini, self.sp_fin, self.sp_cen, self.sp_span):
            w.blockSignals(False)
        if k == "rfe":
            self.sp_top.setValue(cfg["top"])
            self.sp_bot.setValue(cfg["bottom"])
            self.escala["rfe"] = (cfg["top"], cfg["bottom"])
        else:
            self.cb_rbw.setCurrentText(str(cfg["rbw_khz"]))
            self.cb_pts.setCurrentText(str(cfg["puntos"]))
        self.lb_rango.setText(T("Rango entrada: {a:g}–{b:g} MHz, span máx {c:g}").format(
            a=cfg["fmin_mhz"], b=cfg["fmax_mhz"], c=cfg["span_max_mhz"]))
        self.pw.setXRange(cfg["inicio_mhz"], cfg["fin_mhz"], padding=0)
        self._rango_y()
        self._actualizar_controles()
        self._dibujar_overlays()

    def _rango_y(self):
        self.escala[self.activo] = (self.sp_top.value(), self.sp_bot.value())
        off = self.sp_off.value()
        self.pw.setYRange(self.sp_bot.value() + off, self.sp_top.value() + off, padding=0.02)

    def _auto_y(self):
        trazas = [t for t, ck in ((self.ultimo, self.ck_vivo), (self.maxhold, self.ck_max),
                                   (self.prom, self.ck_prom)) if t is not None and ck.isChecked()]
        if not trazas:
            return
        lo = float(min(np.min(t) for t in trazas)) - 5
        hi = float(max(np.max(t) for t in trazas)) + 5
        self.pw.enableAutoRange(axis="y", enable=False)
        self.pw.setYRange(lo, hi, padding=0)

    def _cen_span_a_ini_fin(self):
        c, s = self.sp_cen.value(), self.sp_span.value()
        self.sp_ini.setValue(c - s / 2)
        self.sp_fin.setValue(c + s / 2)

    def _ini_fin_a_cen_span(self):
        i, f = self.sp_ini.value(), self.sp_fin.value()
        self.sp_cen.setValue((i + f) / 2)
        self.sp_span.setValue(abs(f - i))

    def _enviar_config(self, ini, fin, k=None):
        k = k or self.activo
        e = self.eq[k]
        if fin < ini:
            ini, fin = fin, ini
        if k == "rfe":
            c = e.cfg
            if c:
                if fin - ini > c["span_max_mhz"]:
                    fin = ini + c["span_max_mhz"]
                ini, fin = max(ini, c["fmin_mhz"]), min(fin, c["fmax_mhz"])
            top, bot = self.sp_top.value(), self.sp_bot.value()
            if top <= bot:
                top = bot + 10
            e.configurar(ini, fin, top, bot)
            self._log(f"> RFE config {ini:.3f}–{fin:.3f} MHz")
        else:
            e.configurar(ini, fin, puntos=int(self.cb_pts.currentText()),
                         rbw=self.cb_rbw.currentText())

    def _aplicar(self):
        if not self.eq[self.activo].conectado:
            return
        self._rango_y()
        if self.activo == "tsa" and self.cfg:
            self.eq["tsa"].configurar(self.sp_ini.value(), self.sp_fin.value(),
                                      puntos=int(self.cb_pts.currentText()),
                                      rbw=self.cb_rbw.currentText(), entrada=self.cfg["entrada"])
        else:
            self._enviar_config(self.sp_ini.value(), self.sp_fin.value())

    def _elegir_equipo(self, ini, fin):
        """(clave, entrada) del equipo que conviene para el rango, o (None, None)."""
        tsa_ok = self.eq["tsa"].conectado and fin <= TSA_HIGH[1]
        rfe3 = self.eq["rfe"].conectado and ini >= RFE_3G[0] and fin <= RFE_3G[1]
        rfe6 = self.eq["rfe"].conectado and ini >= RFE_6G[0] and fin <= RFE_6G[1]
        if rfe6:
            return "rfe", "main"
        if tsa_ok and rfe3:
            return ("tsa", None) if self.cb_pref.currentText() == "tinySA" else ("rfe", "exp")
        if tsa_ok:
            return "tsa", None
        if rfe3:
            return "rfe", "exp"
        return None, None

    def _ir_a(self, ini, fin):
        k, ent = self._elegir_equipo(ini, fin)
        if k is None:
            if fin <= TSA_HIGH[1] and ini < RFE_3G[0]:
                necesita = T("el tinySA")
            elif ini >= RFE_6G[0] or fin > TSA_HIGH[1]:
                necesita = T("el RF Explorer")
            else:
                necesita = T("el tinySA o el RF Explorer")
            self._log(T("[Para {a:g}–{b:g} MHz hace falta {n} conectado]").format(a=ini, b=fin, n=necesita))
            return
        if k != self.activo:
            self._activar(k)
        if k == "tsa":
            self.eq["tsa"].configurar(ini, fin, puntos=int(self.cb_pts.currentText()),
                                      rbw=self.cb_rbw.currentText())
            return
        c = self.eq["rfe"].cfg
        if c and c["entrada"] == ent:
            self.pendiente = None
            self._enviar_config(ini, fin, "rfe")
        else:
            self.pendiente = ("rfe", ini, fin)
            self.eq["rfe"].cambiar_entrada(ent)
            self._log(T("> RFE cambio a entrada {e}").format(e=ent))

    # --------------------------------------------------------- overlays
    def _dibujar_overlays(self, *_):
        for it in self._overlays:
            self.pw.removeItem(it)
        self._overlays = []
        c = self.cfg
        if not c:
            return
        ini, fin = c["inicio_mhz"], c["fin_mhz"]
        span = max(fin - ini, 1e-6)

        def etiq(x, texto, pos=0.96, color="#9cc7ff", linea=False):
            if x < ini or x > fin:
                return
            pen = pg.mkPen(color, width=1, style=QtCore.Qt.DotLine) if linea else pg.mkPen((0, 0, 0, 0))
            l = pg.InfiniteLine(pos=x, angle=90, movable=False, pen=pen, label=texto,
                                labelOpts={"position": pos, "color": color,
                                           "anchors": [(0.5, 0), (0.5, 0)]})
            l.setZValue(-15)
            self.pw.addItem(l, ignoreBounds=True)
            self._overlays.append(l)

        def region(a, b, rgba, etiqueta=None, pos=0.96, color="#9cc7ff"):
            if b < ini or a > fin:
                return
            r = pg.LinearRegionItem(values=(a, b), movable=False,
                                    brush=pg.mkBrush(*rgba), pen=pg.mkPen((0, 0, 0, 0)))
            r.setZValue(-20)
            self.pw.addItem(r, ignoreBounds=True)
            self._overlays.append(r)
            if etiqueta and (b - a) / span >= 0.01:
                x = min(max((a + b) / 2, ini + span * 0.02), fin - span * 0.02)
                etiq(x, etiqueta, pos, color)

        if self.ck_wifi.isChecked():
            if ini < 2495 and fin > 2401:
                for ch, rgba in ((1, (78, 161, 255, 45)), (6, (255, 170, 60, 45)), (11, (78, 161, 255, 45))):
                    cc = 2412 + 5 * (ch - 1)
                    region(cc - 11, cc + 11, rgba)
                for ch in range(1, 14):
                    cc = 2412 + 5 * (ch - 1)
                    fuerte = ch in (1, 6, 11)
                    etiq(cc, f"ch{ch}", 0.96 if fuerte else 0.90,
                         "#ffffff" if fuerte else "#7f94a8", linea=fuerte)
            canales = list(range(36, 65, 4)) + list(range(100, 145, 4)) + list(range(149, 166, 4))
            mostrar = span <= 300
            for kk, ch in enumerate(canales):
                cc = 5000 + 5 * ch
                rgba = (78, 161, 255, 40) if kk % 2 == 0 else (78, 161, 255, 18)
                region(cc - 10, cc + 10, rgba)
                if mostrar or kk % 2 == 0:
                    etiq(cc, str(ch), 0.96, "#cfe3ff")

        if self.ck_ham.isChecked():
            for nombre, a, b in BANDAS_HAM:
                region(a, b, (60, 207, 145, 28), nombre, 0.08, "#3ccf91")

    # --------------------------------------------------------- barridos
    def on_barrido(self, k, freqs, datos):
        if k != self.activo or self.pausado:
            return
        datos = datos + self.sp_off.value()
        nuevo = (self.freqs is None or len(freqs) != len(self.freqs)
                 or abs(freqs[0] - self.freqs[0]) > 1e-9 or abs(freqs[-1] - self.freqs[-1]) > 1e-9)
        if nuevo:
            self._limpiar()
        self.freqs = freqs
        self.ultimo = datos
        self.t_barridos.append(time.time())

        if self.maxhold is None:
            self.maxhold = datos.copy()
        else:
            np.maximum(self.maxhold, datos, out=self.maxhold)
        n = self.sp_nprom.value()
        if self.prom is None:
            self.prom = datos.copy()
            self.n_prom = 1
        else:
            self.n_prom = min(self.n_prom + 1, n)
            self.prom += (datos - self.prom) / self.n_prom

        self.c_vivo.setData(freqs, datos) if self.ck_vivo.isChecked() else self.c_vivo.clear()
        self.c_max.setData(freqs, self.maxhold) if self.ck_max.isChecked() else self.c_max.clear()
        self.c_prom.setData(freqs, self.prom) if self.ck_prom.isChecked() else self.c_prom.clear()

        if self.ck_pico.isChecked():
            i = int(np.argmax(datos))
            self.pico_pt.setData([freqs[i]], [datos[i]])
            self.pico_tx.setText(f"{freqs[i]:.4f} MHz\n{datos[i]:.1f} dBm")
            self.pico_tx.setPos(freqs[i], datos[i])
        else:
            self.pico_pt.clear()
            self.pico_tx.setText("")
        if self.mk_linea.isVisible():
            self._actualizar_marcador()

        if self.ck_casc.isChecked():
            if self.cascada is None or self.cascada.shape[1] != len(datos):
                self.cascada = np.full((self.PROF_CASCADA, len(datos)), -250.0, dtype=np.float32)
            self.cascada = np.roll(self.cascada, 1, axis=0)
            self.cascada[0] = datos
            # negro = piso de ruido estimado (mediana suavizada) + contraste
            med = float(np.median(datos))
            self.piso_casc = med if self.piso_casc is None else 0.85 * self.piso_casc + 0.15 * med
            negro = self.piso_casc + self.sl_contraste.value()
            blanco = max(self.sp_top.value() + self.sp_off.value(), negro + 15)
            self.img.setImage(self.cascada.T, autoLevels=False, levels=(negro, blanco))
            ancho = (freqs[-1] - freqs[0]) or 1
            self.img.setRect(QtCore.QRectF(freqs[0], 0, ancho, self.PROF_CASCADA))
            self.pw_casc.setYRange(0, self.PROF_CASCADA, padding=0)

    def _limpiar(self, total=False):
        self.maxhold = None
        self.prom = None
        self.n_prom = 0
        self.cascada = None
        self.piso_casc = None
        self.c_max.clear()
        self.c_prom.clear()
        if total:
            self.freqs = None
            self.ultimo = None
            self.c_vivo.clear()
            self.img.clear()
            self.pico_pt.clear()
            self.pico_tx.setText("")

    def _pausa(self):
        self.pausado = not self.pausado
        self.bt_pausa.setText(T("Reanudar") if self.pausado else T("Pausar"))
        e = self.eq[self.activo]
        if e.conectado:
            e.pausar(self.pausado)

    # ------------------------------------------------------- marcadores
    def _click(self, ev):
        if ev.button() != QtCore.Qt.LeftButton or self.freqs is None:
            return
        if not self.pw.sceneBoundingRect().contains(ev.scenePos()):
            return
        p = self.pw.getPlotItem().vb.mapSceneToView(ev.scenePos())
        self.mk_linea.setValue(p.x())
        self.mk_linea.setVisible(True)
        self._actualizar_marcador()

    def _actualizar_marcador(self):
        if self.freqs is None or self.ultimo is None:
            return
        f = self.mk_linea.value()
        i = int(np.clip(np.searchsorted(self.freqs, f), 0, len(self.freqs) - 1))
        v = self.ultimo[i]
        txt = f"M1 {self.freqs[i]:.4f} MHz  {v:.1f} dBm"
        if self.maxhold is not None:
            txt += f"  (max {self.maxhold[i]:.1f})"
        if self.ck_pico.isChecked():
            j = int(np.argmax(self.ultimo))
            txt += T("\nΔ pico: {f:+.4f} MHz, {d:+.1f} dB").format(f=self.freqs[j] - self.freqs[i], d=self.ultimo[j] - v)
        self.mk_tx.setText(txt)
        vr = self.pw.getPlotItem().vb.viewRange()
        self.mk_tx.setPos(self.freqs[i], vr[1][0])

    def _mov(self, pos):
        if self.freqs is None:
            return
        vb = self.pw.getPlotItem().vb
        if self.pw.sceneBoundingRect().contains(pos):
            p = vb.mapSceneToView(pos)
            vr = vb.viewRange()
            self.cursor_tx.setText(f"{p.x():.4f} MHz  {p.y():.1f} dBm")
            self.cursor_tx.setPos(vr[0][1], vr[1][1])

    # --------------------------------------------------------- exportar
    def _nombre(self, ext):
        sello = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        eq = "tinySA" if self.activo == "tsa" else "RFExplorer"
        ent = self.cfg["entrada"] if self.cfg else ""
        os.makedirs(CAPTURAS, exist_ok=True)
        return os.path.join(CAPTURAS, f"espectro_{eq}_{ent}_{sello}.{ext}")

    def _exportar_csv(self):
        if self.ultimo is None or not self.cfg:
            return
        ruta, _ = QtWidgets.QFileDialog.getSaveFileName(self, T("Guardar CSV"),
                                                        self._nombre("csv"), "CSV (*.csv)")
        if not ruta:
            return
        c = self.cfg
        with open(ruta, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["# equipo", self.eq[self.activo].NOMBRE, "entrada", c["entrada"],
                        "RBW_kHz", c["rbw_khz"], "offset_dB", self.sp_off.value()])
            w.writerow(["# fecha", datetime.datetime.now().isoformat(timespec="seconds")])
            w.writerow(["frecuencia_MHz", "vivo_dBm", "max_hold_dBm", "promedio_dBm"])
            for k, fr in enumerate(self.freqs):
                w.writerow([f"{fr:.5f}", f"{self.ultimo[k]:.1f}",
                            f"{self.maxhold[k]:.1f}" if self.maxhold is not None else "",
                            f"{self.prom[k]:.2f}" if self.prom is not None else ""])
        self._log(T("[CSV guardado: {r}]").format(r=ruta))

    def _exportar_png(self):
        ruta, _ = QtWidgets.QFileDialog.getSaveFileName(self, T("Guardar PNG"),
                                                        self._nombre("png"), "PNG (*.png)")
        if not ruta:
            return
        ex = pg.exporters.ImageExporter(self.pw.plotItem)
        ex.parameters()["width"] = 1600
        ex.export(ruta)
        self._log(T("[PNG guardado: {r}]").format(r=ruta))

    # ------------------------------------------------------------ acerca de / idioma
    def _acerca(self):
        repo = f"<br><a href='{REPO}' style='color:#8fb8ff'>{REPO}</a>" if REPO else ""
        QtWidgets.QMessageBox.about(
            self, T("Acerca de"),
            f"<h3>Spectrum Analyzer</h3>"
            f"<p>RF Explorer + tinySA<br>{T('Versión')} {VERSION} — {T(FECHA)}</p>"
            f"<p>{T('Programa para ver y controlar desde la PC un RF Explorer y un tinySA.')}</p>"
            f"<p>{T('Desarrollado por')} <b>{AUTOR}</b>{repo}</p>"
            f"<p style='color:#8a97a3'>Python · PySide6 · pyqtgraph · pyserial</p>")

    def _cambiar_idioma(self, _i):
        nuevo = self.cb_idioma.currentData()
        if nuevo == IDIOMA:
            return
        AJUSTES.setValue("idioma", nuevo)
        AJUSTES.sync()
        msg = EN[ "El idioma se aplicará al reiniciar el programa. ¿Reiniciar ahora?"] if nuevo == "en" \
            else "El idioma se aplicará al reiniciar el programa. ¿Reiniciar ahora?"
        r = QtWidgets.QMessageBox.question(self, EN["Cambiar idioma"] if nuevo == "en" else "Cambiar idioma", msg)
        if r == QtWidgets.QMessageBox.Yes:
            self.close()
            QtCore.QProcess.startDetached(sys.executable, sys.argv)

    # ------------------------------------------------------------ varios
    def _tick(self):
        ahora = time.time()
        self.t_barridos = [t for t in self.t_barridos if ahora - t < 3]
        self.lb_tasa.setText(T("{r:.1f} barridos/s").format(r=len(self.t_barridos) / 3.0))

    def closeEvent(self, ev):
        for e in self.eq.values():
            if e.conectado:
                e.desconectar()
        super().closeEvent(ev)


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("Spectrum Analyzer")
    v = Ventana()
    v.show()
    if "--no-autoconectar" not in sys.argv:
        def arranque():
            v._detectar_y_conectar()
            for k, com in (("rfe", "COM4"), ("tsa", "COM6")):
                if not v.eq[k].ocupado and not v.candidatos[k] and v.cb_p[k].findData(com) >= 0:
                    v.cb_p[k].setCurrentIndex(v.cb_p[k].findData(com))
        QtCore.QTimer.singleShot(300, arranque)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
