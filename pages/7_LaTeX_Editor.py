import streamlit as st
from ui import page

page("LaTeX editor", "🧾")



import streamlit as st
import subprocess
import os
import base64
import tempfile

# 1. Page Configuration
st.title("📝 Minimal LaTeX Editor")

# 2. Boilerplate LaTeX Template
DEFAULT_LATEX = r"""\documentclass{article}
\usepackage[utf8]{inputenc}

\title{Streamlit Overleaf Clone}
\author{Your Name}
\date{\today}

\begin{document}

\maketitle

\section{Introduction}
Welcome to your custom LaTeX editor built with Streamlit! 
Modify the code on the left and click **Compile** to see the changes.

\section{Mathematics}
Here is an inline equation: $E = mc^2$. 

And a rendered block equation:
$$\int_{0}^{1} x^2 \,dx = \frac{1}{3}$$

\end{document}
"""

# 3. Create Side-by-Side Screen Layout
col1, col2 = st.columns(2)

# --- LEFT SIDE: Writing Environment ---
with col1:
    st.subheader("LaTeX Editor")
    # Code Input Area
    tex_input = st.text_area(
        label="Write your TeX code here", 
        value=DEFAULT_LATEX, 
        height=600,
        label_visibility="collapsed"
    )
    compile_btn = st.button("🚀 Compile PDF", type="primary", width="stretch")

# --- RIGHT SIDE: PDF Rendering ---
with col2:
    st.subheader("PDF Preview")
    
    if compile_btn:
        with st.spinner("Compiling document..."):
            try:
                with tempfile.TemporaryDirectory() as workdir:
                    tex_path = os.path.join(workdir, "document.tex")
                    with open(tex_path, "w", encoding="utf-8") as f:
                        f.write(tex_input)

                    result = subprocess.run(
                        ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "document.tex"],
                        cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60,
                    )

                    pdf_path = os.path.join(workdir, "document.pdf")
                    if os.path.exists(pdf_path):
                        with open(pdf_path, "rb") as f:
                            pdf_bytes = f.read()
                        base64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
                        st.markdown(
                            f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600px" type="application/pdf"></iframe>',
                            unsafe_allow_html=True,
                        )
                        st.download_button("Download PDF", pdf_bytes, file_name="document.pdf", mime="application/pdf")
                    else:
                        st.error("Compilation failed. Details below:")
                        st.code(result.stdout)

            except subprocess.TimeoutExpired:
                st.error("Compilation took too long (over 60 seconds) and was stopped.")
            except FileNotFoundError:
                st.error("Error: 'pdflatex' command not found. Please ensure a TeX distribution (like MiKTeX or TeX Live) is installed on your machine.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")
    else:
        st.info("Click 'Compile' on the left side to display the generated document.")

# import streamlit as st
# import subprocess
# import os
# import base64
# from streamlit_monaco import st_monaco

# # 1. Page Configuration
# st.set_page_config(layout="wide", page_title="AI-Powered LaTeX Workspace")
# st.title("📝 Advanced LaTeX Workspace")

# # 2. Comprehensive LaTeX Command Dictionary for Suggestions
# LATEX_DICTIONARY = {
#     r"\beg": r"\begin{document} ... \end{document} (Main document wrapper)",
#     r"\fra": r"\frac{numerator}{denominator} (Fractions)",
#     r"\int": r"\int_{lower}^{upper} x \,dx (Definite Integration)",
#     r"\use": r"\usepackage{packagename} (Import formatting libraries)",
#     r"\sec": r"\section{Section Title} (Create a major header)",
#     r"\sub": r"\subsection{Subtitle} (Create a nested sub-header)",
#     r"\ite": r"\begin{itemize} \item ... \end{itemize} (Bulleted List)",
#     r"\mat": r"\begin{matrix} a & b \\ c & d \end{matrix} (Math Matrix)",
#     r"\alp": r"\alpha (Alpha Greek symbol)",
#     r"\bet": r"\beta (Beta Greek symbol)",
#     r"\sqr": r"\sqrt{value} (Square Root operator)"
# }

# # 3. Default Boilerplate Code Template
# DEFAULT_LATEX = r"""\documentclass[11pt,a4paper]{letter}

# % ---------- Page + spacing ----------
# \usepackage[a4paper,margin=1in]{geometry}
# \usepackage{parskip}
# \usepackage[hidelinks]{hyperref}
# \usepackage{xcolor}
# \usepackage{hyperref}
# \hypersetup{
#     colorlinks=true,
#     urlcolor=blue,
#     citecolor = black
# }
# % ---------- EPFL-like font (sans serif) ----------
# \usepackage{tgheros}            % TeX Gyre Heros (Helvetica-like)
# \renewcommand{\familydefault}{\sfdefault}

# % ---------- Optional: small spacing tweaks ----------
# \setlength{\parskip}{1.5em}
# \setlength{\parindent}{25pt}
# \setlength{\baselineskip}{50pt}
# % \setstretch{1.5}
# % ---------- print bibilograph ----------
# % \usepackage{biblatex}
# \usepackage[backend=biber,style=authoryear]{biblatex}
# \addbibresource{referance.bib}

# % \usepackage[utf8]{inputenc}
# % \usepackage[english]{babel} % Or your preferred language
# % \usepackage[backend=biber, style=authoryear]{biblatex} 
# % \addbibresource{references.bib}



# \begin{document}

# \begin{center}
#     {\LARGE \textbf{Light-Curve and Multi-Band Analysis of Space Debris for Space Sustainability}} \\
#     \vspace{0.5cm}

# \end{center}
# % \textbf{introduction}

# Accurate physical characterization of space debris remains one of the key unresolved challenges in ensuring the long - term sustainability of Earth's orbital environment.
# % Despite advances in space situational awareness and debris monitoring, the physical characterization of orbital debris remains a major challenge for the long-term sustainability of the space environment. 
# As orbital congestion increases, improving the observation and characterization of debris objects is becoming increasingly important for collision risk assessment and sustainable space operations. 
# While object cataloging and orbital tracking have improved substantially, reliable physical characterization of debris objects remains limited. In particular, inferring the material and surface properties of space debris from photometric observations remains difficult because existing brightness models often rely on simplified geometries and limited material reference data.

# Characterization of space debris from archival optical data  (\cite{EPFLref2})  strongly aligns with my experience and future research interests.
# I would like to build on this work by investigating how photometric, multi-band and possibly polarimetric observations can improve the characterization of unresolved debris objects. These are relevant in orbital regimes where unresolved observations and streak-based detections can support debris monitoring.
# I would like to work with Prof. Jean- Paul Kneib and his team's LASTRO Group, research on streak detection and light curve analysis.  My interest in this field developed through my work on the ARIES Data Archive project, where I routinely handle observational data affected by satellite streaks that degrade image quality and reduce scientific value. This exposure led me to study satellite interference in astronomical data and the broader challenge of characterizing debris through observational signatures.

# % \textbf{background}
# My academic background in physics and my research experience in observational data processing have prepared me for doctoral work on debris observation and characterization.
# I completed a Master's degree in Physics with a specialization in Space Physics at the University of Kerala, where I built strong foundation in astronomy, atmospheric physics, and quantitative analysis.
# I am currently a Project Associate at Aryabhatta Research Institute of Observational Sciences (ARIES), where I contribute to the ARIES Data Archive Project.
# This role has strengthened my programming and research skills  while giving me sustained experience with observational data from multiple telescope facilities hosted at ARIES.
# I also received the Best Poster Presentation Award at the international BINA Conference for my work on "Site characterization of Devasthal". This experience strengthened my commitment to pursuing doctoral research.

# I have designed and deployed autonomous, real-time data processing pipelines for three of India's national astronomical facilities including the 3.6 m Devasthal Optical Telescope (DOT) 
# % (code available at: \href{https://github.com/mp-amal/ARIES-archive}{GitHub}).
# Developed in Python, these pipelines homogenize metadata, perform high-precision astrometric calibration, and ingest optical and spectroscopic data into an archival database.\\
# I also analyzed the impact of instrumental and atmospheric effects on seeing at Devasthal, which gave me practical experience in PSF modeling, photometry, and image-quality assessment. We studied how environmental factors such as temperature, humidity, and wind speed influenced seeing conditions at DOT using observations from 2017 to 2023. \textit{This work is currently being prepared for journal publication}.
# In parallel, I am involved in initial space situational awareness activities at ARIES, as well as CMOS camera characterization. I am also developing a project to detect and characterize streaks in ARIES archival data, inspired in part by related work carried out at eSpace, EPFL (\cite{EPFLref1}).\\
# My master's thesis, 
# % completed under the supervision of Dr. Suresh Unnikrishan,
# titled "Exploring the Spatial Clustering of Galaxies in the GAMA Survey using Two-Point Correlation Function", involved implementing the Landy-Szalay estimator and jackknife resampling for uncertainty estimation. This project trained me to work with computationally intensive methods in a high-performance computing environment.

# % Together, these experiences have prepared me well for doctoral research by giving me a strong foundation in large scale data processing, astrometry, photometry, computational analysis and interdisciplinary collaboration.

# % \textbf{motivation and future goles}\\
# Through my work with the ARIES archive and my reading of the literature, I have come to understand that light-curve inversion for debris shape and material class inference remains highly challenging, especially because the results depend strongly on model assumptions. I intend to pursue research on light-curve analysis and photometric characterization of space debris using multi-band and, where feasible, polarimetric observations. The role of atmospheric effects in debris observations further motivates my current work at DOT, where observing conditions directly influence photometric reliability and interpretation. My experience in astrometric calibration can support precise positional measurements that are relevant to orbit determination and trajectory refinement. My experience with high-cadence FITS data, together with my background in photometry and image-quality analysis, would be valuable for generating accurately timed light curves for  inversion pipelines and for debris characterization efforts relevant to active debris removal. My understanding of atmospheric and instrumental limitations on frame quality would also help me account for turbulence, background noise, and observational bias in debris observations. 

# EPFL provides an ideal environment for pursing my doctoral research, as my research focus on optical debris observation, data-driven characterization, and space sustainability. I am especially interested in its work on streak detection and light-curve analysis using archival astronomical data at eSpace, LASTRO. This closely aligns with my experience at ARIES and my goal of advancing photometric characterization of unresolved debris objects.
# With my background in astrometry, photometry, archive-scale data processing, and observational pipeline development, I aim to contribute to the development of robust, scalable methods for debris characterization.
# % I believe I could contribute meaningfully to this research environment while further developing methods for debris characterization.
# Beyond my research activities, I have been closely engaged in organizing workshops and astronomy-related events, and I am committed to transforming scientific findings into wider societal benefits and technological advances. I believe the EPFL PhD Excellence Program would complement my doctoral training by helping me develop leadership while strengthening my engagement with non-academic sectors.

# In summary, I hope to pursue doctoral research that advances the photometric characterization of space debris through light-curve analysis, multi-band observations, and careful modeling of observational limitations.
# % With my background in astrometry, photometry, archive-scale data processing, and observational pipeline development, I believe I can contribute meaningfully to EPFL’s efforts in space sustainability. 
# I am particularly motivated by the opportunity to develop methods that improve debris characterization and support safer, more sustainable use of Earth orbit.



# \begin{center}
#     % \textbf{Referance}
# \end{center}
# \printbibliography

# \end{document}

# """

# # 4. Create Side-by-Side Interface Layout
# col1, col2 = st.columns(2)


# # --- LEFT SIDE: Writing Environment & Intelligent Blue Suggestion Bar ---
# with col1:
#     st.subheader("Interactive Editor")
    
#     # Render the advanced Monaco code editor
#     # tex_input = st_monaco(
#     #     value=DEFAULT_LATEX, 
#     #     height="500px", 
#     #     language="latex"
#     # )
#     tex_input = st_monaco(
#         value=DEFAULT_LATEX, 
#         height="500px", 
#         language="latex",
#         # options={"theme": "vs-dark"}  # Use "vs" for a crisp light-blue setup
#     )



    
#     # --- Dynamic Blue Suggestion Logic ---
#     words = tex_input.split()
#     last_word = words[-1] if words else ""
    
#     suggestion_text = "💡 **Tip:** Type commands like `\\fra`, `\\int`, or `\\beg` to preview their template formatting structures here."
    
#     # Loop through dictionary keys to find if the user is typing a known command
#     for key, template in LATEX_DICTIONARY.items():
#         if last_word and key.startswith(last_word):
#             suggestion_text = f"🔹 **Command Autocomplete Suggestion:** Use `{template}`"
#             break
            
#     # Render the interactive blue line component
#     st.info(suggestion_text)
    
#     # Compilation action button
#     compile_btn = st.button("🚀 Compile LaTeX Document", type="primary", width="stretch")

# # --- RIGHT SIDE: Live File Compiler & Viewer ---
# with col2:
#     st.subheader("Live Document Preview")
    
#     if compile_btn:
#         with st.spinner("Processing TeX assets and compiling PDF..."):
#             try:
#                 # Write current editor workspace buffer to local memory
#                 with open("workspace.tex", "w", encoding="utf-8") as f:
#                     f.write(tex_input)
                
#                 # Execute background local LaTeX operating process 
#                 result = subprocess.run(
#                     ["pdflatex", "-interaction=nonstopmode", "workspace.tex"],
#                     stdout=subprocess.PIPE,
#                     stderr=subprocess.PIPE,
#                     text=True
#                 )
                
#                 # Check for output artifact generation
#                 if os.path.exists("workspace.pdf"):
#                     with open("workspace.pdf", "rb") as f:
#                         base64_pdf = base64.b64encode(f.read()).decode('utf-8')
                    
#                     # Embed target binary content structure inside safe iframe stream
#                     pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="590px" type="application/pdf"></iframe>'
#                     st.markdown(pdf_display, unsafe_allow_html=True)
                    
#                     # Clean tracking logs and temporary cache files from background system
#                     for ext in [".tex", ".log", ".aux", ".pdf"]:
#                         if os.path.exists(f"workspace{ext}"):
#                             os.remove(f"workspace{ext}")
#                 else:
#                     st.error("❌ Compilation Exception! Check output log syntax below:")
#                     st.code(result.stdout)
                    
#             except FileNotFoundError:
#                 st.error("⚠️ **System Error:** 'pdflatex' command execution failed. Please verify that a local LaTeX utility (like MiKTeX or TeX Live) is properly installed on your host system environment variables path.")
#             except Exception as e:
#                 st.error(f"Unexpected operational loop failure: {e}")
#     else:
#         st.info("Your compiled document output stream will be generated here. Press 'Compile LaTeX Document' to refresh.")
