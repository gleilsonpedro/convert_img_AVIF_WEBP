import os
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
import io
import base64

def convert_image(input_path, output_path, format, quality=85):
    """Converte imagem para AVIF/WebP com qualidade especificada"""
    img = Image.open(input_path)
    
    if format.upper() == 'AVIF':
        img.save(output_path, 'AVIF', quality=quality)
    elif format.upper() == 'WEBP':
        img.save(output_path, 'WEBP', quality=quality)
    
    return os.path.getsize(output_path)

def calculate_ssim(original_path, converted_path):
    """Calcula SSIM entre imagens (0-1, quanto maior melhor)"""
    orig = np.array(Image.open(original_path).convert('RGB'))
    conv = np.array(Image.open(converted_path).convert('RGB'))
    
    # Redimensionar para o mesmo tamanho se necessário
    if orig.shape != conv.shape:
        conv = np.array(Image.open(converted_path).resize((orig.shape[1], orig.shape[0])))
    
    # Verificar dimensões mínimas
    min_dim = min(orig.shape[:2])
    if min_dim < 7:
        print(f"Atenção: Imagem muito pequena ({orig.shape[1]}x{orig.shape[0]}). Usando SSIM=1.0")
        return 1.0
    
    # Calcular SSIM com parâmetros atualizados
    try:
        # Usar channel_axis=2 para imagens RGB (altura, largura, canais)
        return ssim(orig, conv, channel_axis=2, data_range=255)
    except ValueError as e:
        print(f"Erro no SSIM para {os.path.basename(original_path)}: {str(e)}")
        return 0.0  # Retorna pior valor em caso de erro

def rate_quality(ssim_value, compression_ratio):
    """Atribui nota com base em SSIM e compressão"""
    # Critérios de avaliação
    if ssim_value >= 0.95 and compression_ratio >= 0.7:
        return "Excelente", 10
    elif ssim_value >= 0.90 and compression_ratio >= 0.5:
        return "Bom", 8
    elif ssim_value >= 0.80 and compression_ratio >= 0.3:
        return "Razoável", 6
    else:
        return "Ruim", 4

def process_images(input_folder, output_folder):
    """Processa todas as imagens na pasta de entrada"""
    os.makedirs(output_folder, exist_ok=True)
    results = []
    
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            input_path = os.path.join(input_folder, filename)
            original_size = os.path.getsize(input_path)
            
            # Testar diferentes qualidades
            for quality in [50, 70, 90]:
                for format in ['AVIF', 'WEBP']:
                    output_filename = f"{os.path.splitext(filename)[0]}_{quality}_{format.lower()}.{format.lower()}"
                    output_path = os.path.join(output_folder, output_filename)
                    
                    try:
                        # Converter e obter tamanho
                        converted_size = convert_image(input_path, output_path, format, quality)
                        
                        # Calcular métricas
                        ssim_value = calculate_ssim(input_path, output_path)
                        compression_ratio = 1 - (converted_size / original_size)
                        
                        # Avaliar qualidade
                        rating, score = rate_quality(ssim_value, compression_ratio)
                        
                        results.append({
                            'Arquivo': filename,
                            'Formato': format,
                            'Qualidade': quality,
                            'Tamanho Original (KB)': round(original_size / 1024, 2),
                            'Tamanho Convertido (KB)': round(converted_size / 1024, 2),
                            'Compressão (%)': round(compression_ratio * 100, 2),
                            'SSIM': round(ssim_value, 4),
                            'Avaliação': rating,
                            'Pontuação': score
                        })
                    except Exception as e:
                        print(f"Erro ao processar {filename}: {str(e)}")
    
    return pd.DataFrame(results)

def create_comparison_plot(df):
    """Cria um gráfico comparativo e retorna como base64"""
    plt.figure(figsize=(12, 6))
    
    # Agrupar dados para o gráfico
    plot_data = df.groupby(['Formato', 'Qualidade'])['Pontuação'].mean().unstack()
    
    # Criar gráfico de barras
    ax = plot_data.plot(kind='bar', figsize=(12, 6), rot=0)
    plt.title('Qualidade Média por Formato e Qualidade', fontsize=16, fontweight='bold')
    plt.ylabel('Pontuação (0-10)', fontsize=12)
    plt.xlabel('Formato', fontsize=12)
    plt.ylim(0, 10.5)  # Definir limite do eixo Y
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.legend(title='Qualidade', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    # Adicionar valores nas barras
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f}", 
                    (p.get_x() + p.get_width() / 2., p.get_height()), 
                    ha='center', va='center', 
                    xytext=(0, 5), 
                    textcoords='offset points')
    
    plt.tight_layout()
    
    # Converter para base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close()
    
    return img_base64

def format_report(df):
    """Formata o relatório como tabela HTML com cores"""
    # Ordenar por pontuação (maior primeiro)
    df_sorted = df.sort_values(by='Pontuação', ascending=False)
    
    # Formatar colunas numéricas
    formatted_df = df_sorted.copy()
    formatted_df['Tamanho Original (KB)'] = formatted_df['Tamanho Original (KB)'].map('{:,.2f}'.format)
    formatted_df['Tamanho Convertido (KB)'] = formatted_df['Tamanho Convertido (KB)'].map('{:,.2f}'.format)
    formatted_df['Compressão (%)'] = formatted_df['Compressão (%)'].map('{:,.2f}%'.format)
    formatted_df['SSIM'] = formatted_df['SSIM'].map('{:,.4f}'.format)
    
    # Aplicar cores baseadas na avaliação
    def highlight_row(row):
        if row['Avaliação'] == 'Excelente':
            return ['background-color: #d4edda'] * len(row)
        elif row['Avaliação'] == 'Bom':
            return ['background-color: #d1ecf1'] * len(row)
        elif row['Avaliação'] == 'Razoável':
            return ['background-color: #fff3cd'] * len(row)
        else:
            return ['background-color: #f8d7da'] * len(row)
    
    # Aplicar estilo
    styled_df = formatted_df.style.apply(highlight_row, axis=1)
    
    # Adicionar título e formatação
    styled_df.set_caption("Relatório de Compressão de Imagens")
    styled_df.set_properties(**{'text-align': 'center'})
    styled_df.set_table_styles([{
        'selector': 'caption',
        'props': [
            ('color', 'black'),
            ('font-size', '16px'),
            ('font-weight', 'bold')
        ]
    }])
    
    return styled_df.to_html()

def save_report(df, img_base64):
    """Salva o relatório completo em HTML"""
    # Criar conteúdo HTML
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Relatório de Compressão de Imagens</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                color: #333;
            }}
            h1 {{
                color: #2c3e50;
                text-align: center;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}
            .plot-container {{
                text-align: center;
                margin: 30px 0;
            }}
            .plot-container img {{
                max-width: 100%;
                border: 1px solid #ddd;
                border-radius: 4px;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 20px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: center;
            }}
            th {{
                background-color: #f2f2f2;
                font-weight: bold;
            }}
            .footer {{
                margin-top: 30px;
                text-align: center;
                color: #7f8c8d;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Relatório de Compressão de Imagens</h1>
            
            <div class="plot-container">
                <h2>Gráfico Comparativo</h2>
                <img src="data:image/png;base64,{img_base64}" alt="Gráfico Comparativo">
            </div>
            
            <h2>Tabela de Resultados</h2>
            {format_report(df)}
            
            <div class="footer">
                <p>Relatório gerado automaticamente • {pd.Timestamp.now().strftime('%d/%m/%Y %H:%M')}</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Salvar arquivo HTML
    with open("relatorio_compressao.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    
    # Também salvar CSV simples
    df.to_csv("relatorio_compressao.csv", index=False)
    
    print("Relatório salvo como 'relatorio_compressao.html' e 'relatorio_compressao.csv'")

# Executar o experimento
if __name__ == "__main__":
    input_folder = "imagens_originais"  # Pasta com imagens de entrada
    output_folder = "imagens_convertidas"  # Pasta para resultados
    
    df = process_images(input_folder, output_folder)
    
    if not df.empty:
        # Criar gráfico
        img_base64 = create_comparison_plot(df)
        
        # Salvar relatório completo
        save_report(df, img_base64)
        
        print("\nAnálise concluída com sucesso!")
        print(f"Total de imagens processadas: {len(df)}")
        print(f"Média de pontuação geral: {df['Pontuação'].mean():.2f}/10")
    else:
        print("Nenhuma imagem foi processada. Verifique a pasta de entrada.")