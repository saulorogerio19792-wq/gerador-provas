import streamlit as st
from fpdf import FPDF
import tempfile
import os

st.set_page_config(page_title="Gerador de Provas Simples", layout="centered")

st.title("📝 Gerador de Provas Acessíveis")
st.markdown("Crie avaliações de forma rápida, com fontes ajustadas e suporte a imagens.")

# 1. Cabeçalho (Texto ou Imagem do modelo da escola)
st.subheader("1. Cabeçalho da Prova")
tipo_cabecalho = st.radio(
    "Como deseja o cabeçalho?", 
    ["Digitar dados básicos", "Enviar foto/modelo do cabeçalho da escola"]
)

cabecalho_dados = {}
if tipo_cabecalho == "Enviar foto/modelo do cabeçalho da escola":
    imagem_cabecalho = st.file_uploader("Envie a imagem do cabeçalho oficial", type=["png", "jpg", "jpeg"])
    cabecalho_dados["tipo"] = "imagem"
    cabecalho_dados["arquivo"] = imagem_cabecalho
else:
    cabecalho_dados["tipo"] = "texto"
    cabecalho_dados["escola"] = st.text_input("Nome da Escola")
    cabecalho_dados["professor"] = st.text_input("Professor(a)")
    cabecalho_dados["disciplina"] = st.text_input("Disciplina")
    cabecalho_dados["turma"] = st.text_input("Turma / Data")

# 2. Acessibilidade (Tamanho da Fonte)
st.subheader("2. Tamanho da Fonte (Acessibilidade)")
tamanho_fonte = st.slider("Tamanho da letra para as questões", min_value=12, max_value=24, value=16)

# 3. Adicionar Questões
st.subheader("3. Questões")
if "questoes" not in st.session_state:
    st.session_state.questoes = []

with st.form("form_questao", clear_on_submit=True):
    enunciado = st.text_area("Enunciado da Questão (Cole aqui o texto e opções da IA se houver)")
    tipo_questao = st.selectbox(
        "Tipo de Resposta", 
        ["Múltipla Escolha (A, B, C, D, E)", "Dissertativa (com linhas para resposta)"]
    )
    img_q = st.file_uploader("Imagem para a questão (Opcional)", type=["png", "jpg", "jpeg"], key="img_q")
    adicionar = st.form_submit_button("Adicionar Questão")
    
    if adicionar and enunciado:
        st.session_state.questoes.append({
            "enunciado": enunciado, 
            "tipo": tipo_questao, 
            "imagem": img_q
        })
        st.success("Questão adicionada!")

# Exibição e Gestão das Questões
if st.session_state.questoes:
    st.markdown("---")
    st.subheader(f"📋 Questões Cadastradas ({len(st.session_state.questoes)})")
    
    for i, q in enumerate(st.session_state.questoes, 1):
        col1, col2 = st.columns([0.85, 0.15])
        with col1:
            st.markdown(f"**Q{i}.** [{q['tipo']}] <br>{q['enunciado']}", unsafe_allow_html=True)
            if q["imagem"]:
                st.image(q["imagem"], width=200)
        with col2:
            if st.button("🗑️ Excluir", key=f"del_{i}"):
                st.session_state.questoes.pop(i-1)
                st.rerun()

# 4. Geração do PDF Final
if st.session_state.questoes:
    st.markdown("---")
    if st.button("Gerar PDF Pronto para Impressão"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Inserir Cabeçalho
        if cabecalho_dados["tipo"] == "imagem" and cabecalho_dados["arquivo"]:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                tmp.write(cabecalho_dados["arquivo"].getvalue())
                tmp_path = tmp.name
            pdf.image(tmp_path, x=10, y=10, w=190)
            pdf.ln(40) # Espaço abaixo da imagem do cabeçalho
            os.unlink(tmp_path)
        else:
            pdf.set_font("helvetica", "B", 14)
            pdf.cell(0, 8, cabecalho_dados.get("escola", "ESCOLA"), ln=True, align="C")
            pdf.set_font("helvetica", "", 11)
            pdf.cell(0, 6, f"Prof: {cabecalho_dados.get('professor', '')} | Disciplina: {cabecalho_dados.get('disciplina', '')}", ln=True, align="C")
            pdf.cell(0, 6, f"Turma/Data: {cabecalho_dados.get('turma', '')}", ln=True, align="C")
            pdf.line(10, pdf.get_y() + 2, 200, pdf.get_y() + 2)
            pdf.ln(8)
            
        # Inserir Questões com o tamanho de fonte escolhido
        for i, q in enumerate(st.session_state.questoes, 1):
            pdf.set_font("helvetica", "B", tamanho_fonte)
            pdf.cell(0, tamanho_fonte * 0.4, f"Questão {i}:", ln=True)
            pdf.set_font("helvetica", "", tamanho_fonte)
            pdf.multi_cell(0, tamanho_fonte * 0.5, q["enunciado"])
            pdf.ln(3)
            
            if q["imagem"]:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_q:
                    tmp_q.write(q["imagem"].getvalue())
                    tmp_q_path = tmp_q.name
                pdf.image(tmp_q_path, w=70)
                pdf.ln(5)
                os.unlink(tmp_q_path)
            
            # Se for dissertativa, adiciona linhas para o aluno escrever
            if "Dissertativa" in q["tipo"]:
                pdf.ln(2)
                for _ in range(3): # Cria 3 linhas pontilhadas/sublinhadas
                    pdf.cell(0, 7, "_" * 95, ln=True, align="C")
                pdf.ln(5)
            else:
                pdf.ln(5)
            
        # Salvar e disponibilizar download
        pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
        pdf.output(pdf_path)
        
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="📥 Baixar PDF da Prova",
                data=f,
                file_name="prova_pronta.pdf",
                mime="application/pdf"
            )
