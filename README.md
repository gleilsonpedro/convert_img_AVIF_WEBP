# 📸 Image Converter Pro

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)](https://github.com/yourusername/image-converter-pro)

> Uma ferramenta poderosa para converter e comparar imagens em formatos modernos (AVIF/WebP) com análise de qualidade automatizada!

## ✨ Funcionalidades

- 🔄 Conversão em massa para AVIF e WebP
- 📊 Análise de qualidade com SSIM (Structural Similarity Index)
- 📈 Geração de relatórios visuais com gráficos comparativos
- 🎯 Avaliação automática de qualidade (Excelente/Bom/Razoável/Ruim)
- 📁 Organização inteligente de arquivos convertidos
- 🎨 Relatórios HTML com tabelas coloridas
- 📱 Preparado para integração com aplicativos Android

## 🚀 Instalação

### Pré-requisitos
- Python 3.8 ou superior
- Pip (gerenciador de pacotes do Python)

### Passos
1. Clone o repositório:

### Crie um ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

### instale as dependências
pip install -r requirements.txt

### organize as imagens que quer converter
projeto/
├── imagens_originais/
│   ├── foto1.jpg
│   ├── foto2.png
│   └── grafico.svg
├── convert.py
└── ...