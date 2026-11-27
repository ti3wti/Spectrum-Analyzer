# Spectrum Analyzer — RF Explorer + tinySA

**Version 1.0 — November 2026** · Developed by **TI3WTI — William Marín**

[English](#english) · [Español](#español)

---

## English

Spectrum Analyzer is a Windows desktop program for viewing and controlling two low-cost handheld spectrum analyzers from a PC, the **RF Explorer** and the **tinySA**, in one window. You choose a band with one click, and the program picks the instrument and the input that cover it. It also tells you which connector the antenna goes on.

<br>

<p align="center">
  <img src="Screenshot_1.png" alt="tinySA on the FM broadcast band" width="900">
</p>
<p align="center"><i>tinySA (LOW input) on the FM broadcast band, with the waterfall below.</i></p>

<br>

### Features

- Live spectrum, **max hold**, **average** and a **waterfall**. The waterfall's black level follows the noise floor, and a contrast slider adjusts it.
- **Peak marker** and a **draggable marker** that shows the difference to the peak.
- **Band presets** in tabs:
  - Amateur HF (160–10 m)
  - Amateur VHF+ (6 m–5 cm)
  - WiFi 2.4 / 5 GHz
  - Other: AM and FM broadcast, airband, marine, satellites, APRS, ISM, UHF TV, cellular, GPS and ADS-B
- **Automatic instrument selection.** Below 960 MHz the program uses the tinySA by default, and above that the RF Explorer. You can choose which one to use between 15 and 960 MHz, where both work.
- **Overlays:**
  - WiFi channel numbers (2.4 GHz channels 1–13, with 1, 6 and 11 highlighted, and 5 GHz channels).
  - IARU Region 2 amateur band edges.
- **Connector indicator.** It shows which connector the antenna goes on, for example *RF Explorer → RIGHT connector*.
- **Automatic detection.** The program finds both instruments by their USB chip, checks that each one really is the instrument it expects, and reconnects automatically if the link drops.
- Software amplitude offset for an external attenuator or LNA, **Auto Y**, and a separate amplitude scale for each instrument.
- **CSV** and **PNG** export to the `Capturas` folder.
- tinySA battery voltage shown in the status bar.
- **English / Spanish** interface.

### Supported hardware

| Instrument | Inputs | Tested with |
|---|---|---|
| RF Explorer 6G Combo | WSUB3G 15–2700 MHz (right) · 6G 4850–6100 MHz (left) | Firmware 1.34 |
| tinySA (basic) | LOW 0.1–350 MHz · HIGH 240–960 MHz | HW V0.3.1, firmware v1.4-333 |

Other RF Explorer models should work, because they use the same serial protocol. For the tinySA, recent firmware is recommended.

<br>

<p align="center">
  <img src="Screenshot_2.png" alt="RF Explorer on the 70 cm band" width="900">
</p>
<p align="center"><i>RF Explorer (WSUB3G module) watching a 70 cm signal. Max hold in red.</i></p>

<br>

### Requirements

- Windows 10 or 11.
- Python 3.10 or newer, from [python.org](https://www.python.org/downloads/). Tick *Add Python to PATH* when you install it.
- Python packages (installed automatically the first time):
  `pyserial`, `numpy`, `PySide6`, `pyqtgraph`
- USB drivers:
  - RF Explorer: Silicon Labs CP210x. Windows usually installs it on its own.
  - tinySA: the standard USB serial (CDC) driver that comes with Windows.

### Installation and use

1. Download or clone this repository.
2. Connect the RF Explorer and/or the tinySA by USB.
3. Double-click **`Spectrum-Analyzer.bat`**. The first run installs the packages listed above.

To install the packages by hand instead:

```
pip install -r requirements.txt
python spectrum_analyzer.py
```

Close any other program that uses the same COM port (RF Explorer for Windows, tinySA-App) before you open this one.

---

## Español

Spectrum Analyzer es un programa de escritorio para Windows que permite ver y controlar desde la PC dos analizadores de espectro portátiles de bajo costo, el **RF Explorer** y el **tinySA**, en una misma ventana. Usted elige una banda con un clic y el programa escoge el equipo y la entrada que la cubren. También le indica en qué conector va la antena.

<br>

<p align="center">
  <img src="Screenshot_1.png" alt="tinySA en la banda de FM comercial" width="900">
</p>
<p align="center"><i>tinySA (entrada LOW) en la banda de FM comercial, con la cascada debajo.</i></p>

<br>

### Funciones

- Espectro en vivo, **max hold**, **promedio** y **cascada**. El negro de la cascada sigue al piso de ruido, y un control de contraste permite ajustarlo.
- **Marcador de pico** y **marcador móvil**, que muestra la diferencia con el pico.
- **Presets de bandas** en pestañas:
  - Radioaficionado HF (160–10 m)
  - Radioaficionado VHF+ (6 m–5 cm)
  - WiFi 2,4 / 5 GHz
  - Otros: AM y FM comercial, aviación, marina, satélites, APRS, ISM, TV UHF, celular, GPS y ADS-B
- **Selección automática del equipo.** Por debajo de 960 MHz el programa usa el tinySA por defecto, y por encima el RF Explorer. Entre 15 y 960 MHz, donde funcionan los dos, usted puede elegir cuál usar.
- **Capas sobre el espectro:**
  - Números de canal WiFi (canales 1–13 de 2,4 GHz, con el 1, 6 y 11 resaltados, y canales de 5 GHz).
  - Límites de las bandas de radioaficionado de la Región 2 de la IARU.
- **Indicador del conector.** Muestra en qué conector va la antena, por ejemplo *RF Explorer → conector DERECHO*.
- **Detección automática.** El programa encuentra los dos equipos por su chip USB, verifica que cada uno sea realmente el equipo que espera y se reconecta solo si se cae la conexión.
- Offset de amplitud por software para un atenuador o LNA externo, **Auto Y** y escala de amplitud propia para cada equipo.
- Exportación a **CSV** y **PNG** en la carpeta `Capturas`.
- Voltaje de la batería del tinySA en la barra de estado.
- Interfaz en **español / inglés**.

### Equipos compatibles

| Equipo | Entradas | Probado con |
|---|---|---|
| RF Explorer 6G Combo | WSUB3G 15–2700 MHz (derecho) · 6G 4850–6100 MHz (izquierdo) | Firmware 1.34 |
| tinySA (básico) | LOW 0,1–350 MHz · HIGH 240–960 MHz | HW V0.3.1, firmware v1.4-333 |

Otros modelos de RF Explorer deberían funcionar, porque usan el mismo protocolo serie. Para el tinySA se recomienda un firmware reciente.

<br>

<p align="center">
  <img src="Screenshot_2.png" alt="RF Explorer en la banda de 70 cm" width="900">
</p>
<p align="center"><i>RF Explorer (módulo WSUB3G) observando una señal en 70 cm. Max hold en rojo.</i></p>

<br>

### Requisitos

- Windows 10 u 11.
- Python 3.10 o superior, desde [python.org](https://www.python.org/downloads/). Marque *Add Python to PATH* al instalarlo.
- Bibliotecas de Python (se instalan solas la primera vez):
  `pyserial`, `numpy`, `PySide6`, `pyqtgraph`
- Controladores USB:
  - RF Explorer: Silicon Labs CP210x. Normalmente Windows lo instala solo.
  - tinySA: el controlador USB serie (CDC) estándar que trae Windows.

### Instalación y uso

1. Descargue o clone este repositorio.
2. Conecte el RF Explorer y/o el tinySA por USB.
3. Abra **`Spectrum-Analyzer.bat`** con doble clic. La primera vez instala las bibliotecas indicadas arriba.

Para instalar las bibliotecas a mano:

```
pip install -r requirements.txt
python spectrum_analyzer.py
```

Antes de abrir este programa, cierre cualquier otro que use el mismo puerto COM (RF Explorer for Windows, tinySA-App).

---

**TI3WTI — William Marín** · Cartago, Costa Rica
