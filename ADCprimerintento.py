#!/usr/bin/env python3
"""
🎛️ CONVERSOR ADC PROFESIONAL - App Web
Autor: [Tu Nombre]
Repositorio: https://github.com/tuusuario/adc-converter-pro
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
import numpy as np
from src.adc_converter import ADCConverter

# Configuración de la página
st.set_page_config(
    page_title="Conversor ADC Profesional",
    page_icon="🎛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Header de la aplicación
    st.title("🎛️ CONVERSOR ADC PROFESIONAL")
    st.markdown("---")
    
    # Inicializar conversor en session state
    if 'converter' not in st.session_state:
        st.session_state.converter = ADCConverter()
    
    # Sidebar para configuración
    with st.sidebar:
        st.header("⚙️ Configuración")
        
        # Configuración de variable
        st.subheader("Variable de Campo")
        tipo_variable = st.selectbox(
            "Tipo de Variable",
            ['Presión', 'Temperatura', 'Flujo', 'Nivel', 'Personalizado']
        )
        
        # Mapeo de unidades
        unidades_map = {
            'Presión': 'psi', 'Temperatura': '°C', 
            'Flujo': 'L/min', 'Nivel': '%', 'Personalizado': 'unidades'
        }
        unidad = st.text_input("Unidades", value=unidades_map[tipo_variable])
        
        col1, col2 = st.columns(2)
        with col1:
            minimo = st.number_input("Mínimo", value=0.0, step=1.0)
        with col2:
            maximo = st.number_input("Máximo", value=100.0, step=1.0)
        
        tipo_senal = st.selectbox(
            "Tipo de Señal",
            ['0-5V', '0-10V', '4-20mA', '0-20mA', '1-5V', '±10V', '±5V'],
            index=2
        )
        
        # Configuración ADC
        st.subheader("Configuración ADC")
        bits_adc = st.selectbox(
            "Resolución ADC",
            [8, 10, 12, 16, 24, 32],
            index=2,
            format_func=lambda x: f"{x} bits"
        )
        
        v_ref = st.number_input("Voltaje Referencia (V)", value=5.0, step=0.1)
        
        # Valor actual a convertir
        st.subheader("Valor a Convertir")
        valor_actual = st.number_input(
            f"Valor actual ({unidad})",
            value=50.0,
            step=1.0,
            min_value=float(minimo),
            max_value=float(maximo)
        )
    
    # Área principal de la aplicación
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📊 Resultados de Conversión")
        
        if st.button("🔄 Realizar Conversión", type="primary"):
            variable_config = {
                'tipo': tipo_variable,
                'unidad': unidad,
                'minimo': minimo,
                'maximo': maximo,
                'tipo_senal': tipo_senal
            }
            
            adc_config = {
                'bits': bits_adc,
                'v_ref': v_ref
            }
            
            resultado = st.session_state.converter.calcular_conversion(
                variable_config, adc_config, valor_actual
            )
            
            if 'error' not in resultado:
                # Mostrar resultados en métricas
                col_met1, col_met2, col_met3, col_met4 = st.columns(4)
                
                with col_met1:
                    st.metric("Valor Digital", resultado['valor_digital'])
                with col_met2:
                    st.metric("Voltaje", f"{resultado['voltaje']:.4f} V")
                with col_met3:
                    st.metric("Porcentaje", f"{resultado['porcentaje']}%")
                with col_met4:
                    st.metric("Resolución", f"{resultado['resolucion']:.8f} V")
                
                # Mostrar representaciones numéricas
                st.subheader("Representaciones Numéricas")
                col_rep1, col_rep2, col_rep3 = st.columns(3)
                
                with col_rep1:
                    st.code(f"Binario: {resultado['binario']}")
                with col_rep2:
                    st.code(f"Hexadecimal: 0x{resultado['hexadecimal']}")
                with col_rep3:
                    st.code(f"Octal: 0o{resultado['octal']}")
                
                # Información técnica
                with st.expander("📋 Información Técnica Detallada"):
                    st.write(f"**Error de Cuantización:** ±{resultado['error_cuantizacion']:.8f} V")
                    st.write(f"**Rango Digital:** {resultado['rango_digital']}")
                    st.write(f"**Combinaciones Posibles:** {resultado['combinaciones']}")
                    st.write(f"**Timestamp:** {resultado['timestamp']}")
            else:
                st.error(f"❌ Error: {resultado['error']}")
    
    with col2:
        st.header("📈 Visualización")
        
        # Generar gráfica de linealidad
        if st.button("📊 Generar Gráfica de Linealidad"):
            variable_config = {
                'minimo': minimo,
                'maximo': maximo,
                'unidad': unidad,
                'tipo_senal': tipo_senal
            }
            
            adc_config = {
                'bits': bits_adc,
                'v_ref': v_ref
            }
            
            tabla = st.session_state.converter.generar_tabla_completa(
                variable_config, adc_config, puntos=20
            )
            
            if tabla:
                df = pd.DataFrame(tabla)
                fig = px.line(
                    df, 
                    x='variable_actual', 
                    y='valor_digital',
                    title=f'Característica de Conversión ADC ({bits_adc} bits)',
                    labels={'variable_actual': f'Variable ({unidad})', 'valor_digital': 'Valor Digital'}
                )
                fig.update_traces(line=dict(width=3), marker=dict(size=8))
                st.plotly_chart(fig, use_container_width=True)
    
    # Tabla completa de conversión
    st.header("📋 Tabla de Conversión Completa")
    if st.button("Generar Tabla Completa"):
        variable_config = {
            'minimo': minimo,
            'maximo': maximo,
            'unidad': unidad,
            'tipo_senal': tipo_senal
        }
        
        adc_config = {
            'bits': bits_adc,
            'v_ref': v_ref
        }
        
        tabla = st.session_state.converter.generar_tabla_completa(
            variable_config, adc_config, puntos=10
        )
        
        if tabla:
            df = pd.DataFrame(tabla)
            # Formatear columnas para mostrar
            df_display = df[['variable_actual', 'valor_digital', 'voltaje', 'binario', 'porcentaje']].copy()
            df_display['variable_actual'] = df_display['variable_actual'].round(3)
            df_display['voltaje'] = df_display['voltaje'].round(4)
            df_display['porcentaje'] = df_display['porcentaje'].round(2)
            df_display.columns = ['Valor', 'Digital', 'Voltaje (V)', 'Binario', '%']
            
            st.dataframe(df_display, use_container_width=True)
            
            # Opción de exportación
            csv = df_display.to_csv(index=False)
            st.download_button(
                label="📥 Descargar CSV",
                data=csv,
                file_name=f"conversion_adc_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )

if __name__ == "__main__":
    main()