# 🎯 Mini-Ghidra Universal Forensics Suite v7.0.0

[![Python Version](https://shields.io)](https://python.org)
[![Platform Support](https://shields.io)](https://linuxmint.com)
[![License](https://shields.io)](LICENSE)

**Mini-Ghidra Universal** es una suite gráfica multi-pestaña de análisis estático y sandbox forense diseñada para auditar scripts de Python (`.py`) y binarios ejecutables de Windows (`.exe`) desde entornos GNU/Linux. La herramienta combina ingeniería inversa estructural mediante Árboles de Sintaxis Abstracta (AST) con heurística analítica de archivos basada en firmas criptográficas e indicadores de compromiso (IOCs).

---

## 🚀 Características Clave

- **Análisis Híbrido Multi-Formato:** Soporte simultáneo para la auditoría de scripts interpretados de Python y binarios compilados de Windows Portable Executable (PE).
- **Entorno Multi-Pestaña Estable:** Interfaz gráfica reactiva desarrollada sobre `Tkinter` (clam theme) orientada a la investigación simultánea de múltiples amenazas aisladas en memoria.
- **Motor Heurístico por Base de Datos:** Escáner dinámico alimentado por reglas JSON locales y remotas capaces de identificar ofuscación Base64, inyecciones de código y llamadas de red sospechosas.
- **Resaltado Sintáctico Forense:** Marcaje visual reactivo con código de colores (Rojo Crítico / Naranja Advertencia) para funciones de alto riesgo del sistema.
- **Auditoría de Código Global (Raw Strings):** Captura y aislamiento de código malicioso estructurado fuera de funciones conocidas en la raíz de los archivos.

---

## 🔬 Metodología Forense de Análisis PE (Windows)

El motor PE integrado implementa algoritmos de ciberseguridad avanzada para la clasificación proactiva de ejecutables comerciales frente a payloads de malware:

### 📊 Medición de Entropía por Búfer de Alta Velocidad
La entropía de Shannon mide la aleatoriedad de los bytes en una escala del `0.0000` (orden puro) al `8.0000` (caos absoluto). El software lee los binarios mediante bloques optimizados de `64KB` en memoria:
- **Entropía > 7.0000:** Clasificación automática de riesgo. Indica con alta probabilidad estadística que el binario está cifrado, empacado o camuflado por un empaquetador de malware (**Crypter/Packer**) para evadir antivirus tradicionales.
- **Filtro Lógico de Tamaño (>15MB):** Discriminación inteligente para instaladores o software comercial inflado (*bloated*). Si el archivo excede los 15 MB, omite de forma segura el cálculo matemático pesado para garantizar rendimiento instantáneo, manteniendo el acceso a las cabeceras.

### 🔌 Extracción de la Tabla de Importaciones (IAT)
Mapea de forma dinámica la *Import Address Table* (IAT) del ejecutable, listando las librerías dinámicas (`.dll`) y las APIs nativas de Windows que el programa planea invocar en tiempo de ejecución para detectar tácticas de malware:
- **Evasión / Inyección de Procesos:** Rastreo de firmas como `VirtualAlloc`, `WriteProcessMemory` o `CreateRemoteThread`.
- **Droppers / Red:** Identificación de llamadas a `URLDownloadToFile` o `InternetOpen`.

---

## 🛠 Requisitos y Dependencias

La suite aprovecha al máximo las librerías del sistema y requiere las siguientes dependencias globales de Python 3:

```bash
# Instalación de dependencias nativas en Linux Mint / Debian
sudo apt update
sudo apt install -y python3 python3-tk python3-pefile python3-future
```

---

## 📦 Instalación y Despliegue en Linux Mint 21.3

### Instalación por Paquete Nativo `.deb`
Si has compilado el paquete de distribución oficial, puedes instalarlo a nivel de sistema operativo ejecutando:

```bash
sudo dpkg -i mini-ghidra-universal_7.0.0_all.deb
sudo update-desktop-database /usr/share/applications
```

Una vez instalado, se integrará de forma nativa en tu entorno de escritorio (Cinnamon, MATE, XFCE). Puedes lanzarlo buscando **"Mini-Ghidra Universal"** en tu menú de aplicaciones o escribiendo directamente en cualquier terminal:

```bash
mini-ghidra
```

---

## 📂 Estructura de Rutas del Sistema

Para cumplir con los estándares jerárquicos de archivos en GNU/Linux, el software opera bajo las siguientes rutas de almacenamiento de datos:

- **Ejecutable del Sistema:** `/usr/share/mini-ghidra/mini-ghidra`
- **Enlace Simbólico Global:** `/usr/bin/mini-ghidra`
- **Base de Datos Global de Firmas:** `/usr/share/mini-ghidra/rules.json`
- **Persistencia de Actualizaciones de Usuario:** `~/.config/mini-ghidra/rules.json` (Evita requerir permisos `sudo` para sincronizaciones por red).

---

## 🛡 Licencia

Este proyecto está bajo la Licencia MIT. Para más detalles, consulte el archivo `LICENSE`.
