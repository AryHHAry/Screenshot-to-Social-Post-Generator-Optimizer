"""
Screenshot to Social Post Generator Optimizer
Created by Ary HH (aryhharyanto@proton.me)
Micro SaaS untuk optimasi content creation Indonesia 2026
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import io
import base64
from datetime import datetime
import json
import cv2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
from fpdf import FPDF

# Konfigurasi halaman
st.set_page_config(
    page_title="Screenshot to Social Post Optimizer",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk styling profesional
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Noto+Sans:wght@400;600&display=swap');
    
    .main-header {
        font-family: 'Playfair Display', serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3.5rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .sub-header {
        font-family: 'Noto Sans', sans-serif;
        text-align: center;
        color: #4a5568;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 25px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        border: none;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
    }
    
    .footer {
        text-align: center;
        padding: 2rem;
        color: #718096;
        font-size: 0.9rem;
        border-top: 1px solid #e2e8f0;
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

# Fungsi helper untuk kalkulasi engagement
class EngagementCalculator:
    
    @staticmethod
    def calculate_image_quality(image):
        """Hitung kualitas gambar menggunakan sharpness dan contrast"""
        # Convert to OpenCV format
        img_array = np.array(image.convert('RGB'))
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Sharpness (Laplacian variance)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness = min(100, (laplacian_var / 100) * 100)
        
        # Contrast
        contrast = gray.std()
        contrast_score = min(100, (contrast / 50) * 100)
        
        # Combined quality score
        quality = (sharpness * 0.6 + contrast_score * 0.4)
        return quality
    
    @staticmethod
    def calculate_hashtag_match(hashtags, trending_hashtags):
        """Hitung kecocokan hashtag dengan trending menggunakan TF-IDF"""
        if not hashtags or not trending_hashtags:
            return 0
        
        all_tags = hashtags + trending_hashtags
        vectorizer = TfidfVectorizer()
        
        try:
            tfidf_matrix = vectorizer.fit_transform(all_tags)
            user_vec = tfidf_matrix[:len(hashtags)]
            trend_vec = tfidf_matrix[len(hashtags):]
            
            similarity = cosine_similarity(user_vec, trend_vec)
            match_score = min(10, similarity.mean() * 10)
            return match_score
        except:
            return 5  # Default score
    
    @staticmethod
    def calculate_caption_optimality(caption, target_length):
        """Hitung optimalitas panjang caption"""
        word_count = len(caption.split())
        
        if target_length == "short":
            optimal_range = (10, 30)
        elif target_length == "medium":
            optimal_range = (30, 60)
        else:  # long
            optimal_range = (60, 100)
        
        if optimal_range[0] <= word_count <= optimal_range[1]:
            return 5
        elif word_count < optimal_range[0]:
            return 3
        else:
            return 2
    
    @staticmethod
    def detect_spam_risk(caption, hashtags):
        """Deteksi risiko spam dari caption dan hashtag"""
        risk = 0
        
        # Terlalu banyak emoji
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            "]+", flags=re.UNICODE)
        emoji_count = len(emoji_pattern.findall(caption))
        if emoji_count > 5:
            risk += 10
        
        # Terlalu banyak hashtag
        if len(hashtags) > 10:
            risk += 15
        
        # All caps
        if caption.isupper():
            risk += 20
        
        # Kata-kata spam umum
        spam_words = ['free', 'click here', 'buy now', 'limited time', 'act now']
        for word in spam_words:
            if word.lower() in caption.lower():
                risk += 5
        
        return min(100, risk)
    
    @staticmethod
    def calculate_engagement_score(image_quality, hashtag_match, caption_optimality, spam_risk, platform):
        """Kalkulasi engagement score prediksi"""
        base_score = 50
        
        # Platform multiplier
        platform_multipliers = {
            "Twitter": 1.0,
            "LinkedIn": 1.2,
            "Instagram": 1.1
        }
        multiplier = platform_multipliers.get(platform, 1.0)
        
        # Formula utama
        score = (
            base_score +
            (hashtag_match * 10) +
            (image_quality * 0.5) +
            (caption_optimality * 5) -
            (spam_risk * 0.5)
        ) * multiplier
        
        return max(0, min(100, score))
    
    @staticmethod
    def predict_metrics(engagement_score, platform):
        """Prediksi likes, shares, views berdasarkan engagement score"""
        # Base metrics berdasarkan platform
        base_metrics = {
            "Twitter": {"likes": 50, "shares": 10, "views": 500},
            "LinkedIn": {"likes": 100, "shares": 20, "views": 800},
            "Instagram": {"likes": 150, "shares": 15, "views": 1000}
        }
        
        base = base_metrics.get(platform, base_metrics["Twitter"])
        multiplier = engagement_score / 50
        
        predicted = {
            "likes": int(base["likes"] * multiplier),
            "shares": int(base["shares"] * multiplier),
            "views": int(base["views"] * multiplier)
        }
        
        return predicted

# Fungsi untuk generate caption AI
def generate_ai_caption(image_desc, platform, length, hashtags):
    """Generate caption engaging berdasarkan deskripsi gambar"""
    
    # Template caption berdasarkan platform
    templates = {
        "Twitter": {
            "short": "💡 {desc} {hashtags}",
            "medium": "📌 {desc}\n\nYang setuju drop like! 👇\n{hashtags}",
            "long": "🔥 {desc}\n\nMenurut kalian gimana? Share pengalaman kalian di komen!\n\n{hashtags}"
        },
        "LinkedIn": {
            "short": "{desc}\n\n{hashtags}",
            "medium": "📊 Insight penting:\n\n{desc}\n\nSetuju? Share pendapat Anda!\n\n{hashtags}",
            "long": "💼 Professional insights:\n\n{desc}\n\nDi industri kita, hal ini sangat relevan. Bagaimana menurut pengalaman Anda? Mari diskusi di kolom komentar.\n\n{hashtags}"
        },
        "Instagram": {
            "short": "{desc} ✨\n.\n{hashtags}",
            "medium": "{desc} 📸\n.\nDouble tap kalau setuju! 💙\n.\n{hashtags}",
            "long": "{desc} 🌟\n.\nSave post ini untuk referensi nanti! Tag teman yang perlu lihat ini 👥\n.\n{hashtags}"
        }
    }
    
    # Pilih template
    template = templates.get(platform, templates["Twitter"]).get(length, templates[platform]["medium"])
    
    # Format hashtags
    hashtag_str = " ".join([f"#{tag.strip('#')}" for tag in hashtags])
    
    # Generate caption
    caption = template.format(desc=image_desc, hashtags=hashtag_str)
    
    return caption

# Fungsi untuk crop dan format gambar
def format_image_for_platform(image, platform, style_theme):
    """Format gambar sesuai platform dan style"""
    
    # Ratio berdasarkan platform
    ratios = {
        "Twitter": (1, 1),  # Square
        "LinkedIn": (16, 9),  # Wide
        "Instagram": (9, 16)  # Story
    }
    
    ratio = ratios.get(platform, (1, 1))
    
    # Calculate new dimensions
    width, height = image.size
    target_ratio = ratio[0] / ratio[1]
    current_ratio = width / height
    
    if current_ratio > target_ratio:
        # Too wide, crop width
        new_width = int(height * target_ratio)
        left = (width - new_width) // 2
        image = image.crop((left, 0, left + new_width, height))
    else:
        # Too tall, crop height
        new_height = int(width / target_ratio)
        top = (height - new_height) // 2
        image = image.crop((0, top, width, top + new_height))
    
    # Resize untuk optimal size
    if platform == "Instagram":
        image = image.resize((1080, 1920), Image.Resampling.LANCZOS)
    elif platform == "LinkedIn":
        image = image.resize((1200, 675), Image.Resampling.LANCZOS)
    else:  # Twitter
        image = image.resize((1200, 1200), Image.Resampling.LANCZOS)
    
    # Apply style theme
    if "dark" in style_theme.lower():
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(0.8)
    elif "minimalist" in style_theme.lower():
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(0.7)
    
    # Add border/frame
    border_size = 20
    bordered = Image.new('RGB', 
                         (image.size[0] + border_size * 2, 
                          image.size[1] + border_size * 2), 
                         color='white' if 'minimalist' in style_theme.lower() else '#667eea')
    bordered.paste(image, (border_size, border_size))
    
    return bordered

# Fungsi untuk create trending hashtags (mock data)
def get_trending_hashtags(platform):
    """Get trending hashtags berdasarkan platform"""
    trending = {
        "Twitter": ["teknologi", "digital", "indonesia", "bisnis", "startup"],
        "LinkedIn": ["professional", "karir", "leadership", "productivity", "innovation"],
        "Instagram": ["lifestyle", "creative", "inspo", "goals", "motivation"]
    }
    return trending.get(platform, trending["Twitter"])

# Fungsi untuk export hasil
def create_download_link(content, filename, file_type="text"):
    """Create download link untuk file"""
    if file_type == "image":
        buffered = io.BytesIO()
        content.save(buffered, format="PNG")
        b64 = base64.b64encode(buffered.getvalue()).decode()
        href = f'<a href="data:image/png;base64,{b64}" download="{filename}">📥 Download {filename}</a>'
    else:
        b64 = base64.b64encode(content.encode()).decode()
        href = f'<a href="data:text/plain;base64,{b64}" download="{filename}">📥 Download {filename}</a>'
    return href

def generate_pdf_report(post_data):
    """Generate a PDF report for the optimized post"""
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(102, 126, 234)
    pdf.cell(0, 15, "Social Post Optimization Report", ln=True, align="C")
    
    # Date and User
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="R")
    pdf.ln(5)
    
    # Platform Info
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, f"Platform: {post_data['platform']}", ln=True)
    pdf.ln(5)
    
    # Optimized Image
    if "image" in post_data:
        # Save image to temp buffer for PDF inclusion
        img_buf = io.BytesIO()
        post_data["image"].save(img_buf, format="PNG")
        img_buf.seek(0)
        
        # Add image to PDF
        # We'll use a standard width and let fpdf calculate height
        pdf.image(img_buf, x=10, w=100)
        pdf.ln(5)
    
    # Caption
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Generated Caption:", ln=True)
    pdf.set_font("Helvetica", "", 12)
    # Handle potentially long captions with multi_cell
    pdf.multi_cell(0, 8, post_data['caption'])
    pdf.ln(5)
    
    # Metrics
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Engagement Predictions:", ln=True)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, f"- Engagement Score: {post_data['engagement_score']:.1f}%", ln=True)
    pdf.cell(0, 8, f"- Predicted Likes: {post_data['metrics']['likes']}", ln=True)
    pdf.cell(0, 8, f"- Predicted Shares: {post_data['metrics']['shares']}", ln=True)
    pdf.cell(0, 8, f"- Predicted Views: {post_data['metrics']['views']}", ln=True)
    pdf.ln(5)
    
    # Recommendations
    if post_data.get('recommendations'):
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Actionable Recommendations:", ln=True)
        pdf.set_font("Helvetica", "", 12)
        for rec in post_data['recommendations']:
            # Clean icons from recommendations for PDF
            clean_rec = re.sub(r'[^\x00-\x7F]+', '', rec).strip()
            pdf.multi_cell(0, 8, f"- {clean_rec}")
    
    pdf_output = pdf.output()
    return pdf_output

def create_pdf_analytics_report(df_benchmark):
    """Generate a PDF analytics report from benchmark data"""
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(118, 75, 162)
    pdf.cell(0, 15, "Social Media Analytics Report", ln=True, align="C")
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="R")
    pdf.ln(10)
    
    # Table Header
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(102, 126, 234)
    pdf.set_text_color(255, 255, 255)
    
    col_widths = [50, 45, 45, 45]
    headers = list(df_benchmark.columns)
    
    for i in range(len(headers)):
        pdf.cell(col_widths[i], 10, headers[i], border=1, align="C", fill=True)
    pdf.ln()
    
    # Table Content
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(0, 0, 0)
    
    for _, row in df_benchmark.iterrows():
        for i in range(len(row)):
            pdf.cell(col_widths[i], 10, str(row[i]), border=1, align="C")
        pdf.ln()
    
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 8, "This report provides a comparison of your post performance expectations against industry benchmarks for 2026.")
    
    return pdf.output()

# Main App
def main():
    # Header
    st.markdown('<h1 class="main-header">📸 Screenshot to Social Post Optimizer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Transform Screenshots into Engaging Social Media Posts with AI</p>', unsafe_allow_html=True)
    
    # Vision section
    with st.expander("🎯 Vision & Tujuan Project"):
        st.markdown("""
        **Tools ini bertujuan membangun micro SaaS Screenshot-to-Social-Post Generator untuk Indonesia**, 
        membantu content creator optimasi repurpose visual, dengan AI caption/formatting untuk tren 2026 
        dan scale ke full content suite enterprise.
        
        **Fitur Utama:**
        - 🤖 AI Caption Generator dengan engagement optimization
        - 🎨 Multi-platform formatting (Twitter/LinkedIn/Instagram)
        - 📊 Predictive engagement analytics
        - 🚀 Batch processing untuk efisiensi
        - 💡 Actionable recommendations untuk improve engagement
        """)
    
    # Warning box
    st.markdown("""
    <div class="warning-box">
        ⚠️ <strong>Disclaimer:</strong> Estimasi engagement adalah prediksi kasar berdasarkan best practices 
        dan bukan jaminan hasil aktual. Konsultasi dengan profesional marketing direkomendasikan 
        untuk strategi content yang komprehensif.
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar untuk settings
    st.sidebar.title("⚙️ Pengaturan")
    
    # Language toggle
    language = st.sidebar.radio("🌐 Language / Bahasa", ["Indonesia", "English"])
    
    # User info
    st.sidebar.subheader("👤 User Information")
    user_name = st.sidebar.text_input("Nama / Name", value="Anonymous")
    current_date = st.sidebar.date_input("Tanggal / Date", value=datetime.now())
    
    # Main content area dengan tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload & Transform", "📊 Analytics & Optimization", "📁 Batch Processing"])
    
    with tab1:
        st.header("Upload & Transform Screenshot")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Upload file
            uploaded_file = st.file_uploader(
                "Upload Screenshot atau Image (PNG/JPG)",
                type=['png', 'jpg', 'jpeg'],
                help="Upload gambar yang ingin dioptimasi untuk social media"
            )
            
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="Original Image", use_container_width=True)
                
                # Image format type
                image_format = st.selectbox(
                    "Tipe Konten",
                    ["UI Screenshot", "Code Snippet", "Chart/Graph", "General Image"]
                )
                
                # Manual description
                manual_desc = st.text_area(
                    "Deskripsi Manual (opsional)",
                    placeholder="Tambahkan deskripsi untuk context lebih baik...",
                    height=100
                )
        
        with col2:
            st.subheader("🎨 Style & Platform Settings")
            
            # Platform target
            platform = st.selectbox(
                "Platform Target",
                ["Twitter", "LinkedIn", "Instagram"]
            )
            
            # Style theme
            style_theme = st.selectbox(
                "Style Theme",
                ["Dark Mode", "Minimalist", "Colorful", "Professional"]
            )
            
            # Caption length
            caption_length = st.radio(
                "Panjang Caption",
                ["short", "medium", "long"],
                horizontal=True
            )
            
            # Hashtag suggester
            st.subheader("🏷️ Hashtag Suggester")
            num_hashtags = st.slider("Jumlah Hashtag", 3, 10, 5)
            
            custom_keywords = st.text_input(
                "Keywords untuk Hashtag",
                placeholder="content, creator, marketing"
            )
        
        # Generate button
        if uploaded_file and st.button("🚀 Generate Optimized Post", type="primary"):
            with st.spinner("🎨 Generating optimized content..."):
                
                # Process image
                formatted_image = format_image_for_platform(image, platform, style_theme)
                
                # Calculate metrics
                image_quality = EngagementCalculator.calculate_image_quality(image)
                
                # Generate hashtags
                if custom_keywords:
                    keywords = [k.strip() for k in custom_keywords.split(',')]
                else:
                    keywords = ["content", "creator", "social"]
                
                trending = get_trending_hashtags(platform)
                hashtag_match = EngagementCalculator.calculate_hashtag_match(
                    keywords[:num_hashtags], 
                    trending
                )
                
                # Generate caption
                if manual_desc:
                    image_desc = manual_desc
                else:
                    if image_format == "Code Snippet":
                        image_desc = "Code snippet yang clean dan informatif untuk developer community"
                    elif image_format == "UI Screenshot":
                        image_desc = "UI design showcase dengan attention to detail"
                    elif image_format == "Chart/Graph":
                        image_desc = "Data visualization yang insightful untuk business analytics"
                    else:
                        image_desc = "Visual content yang engaging dan eye-catching"
                
                ai_caption = generate_ai_caption(
                    image_desc, 
                    platform, 
                    caption_length, 
                    keywords[:num_hashtags]
                )
                
                caption_optimality = EngagementCalculator.calculate_caption_optimality(
                    ai_caption, 
                    caption_length
                )
                
                spam_risk = EngagementCalculator.detect_spam_risk(
                    ai_caption, 
                    keywords[:num_hashtags]
                )
                
                # Calculate engagement score
                engagement_score = EngagementCalculator.calculate_engagement_score(
                    image_quality,
                    hashtag_match,
                    caption_optimality,
                    spam_risk,
                    platform
                )
                
                # Predict metrics
                predicted_metrics = EngagementCalculator.predict_metrics(
                    engagement_score, 
                    platform
                )
                
                # Display results
                st.markdown("---")
                st.markdown('<div class="success-box">✅ <strong>Post berhasil dioptimasi!</strong></div>', unsafe_allow_html=True)
                
                # Show formatted image
                col_img, col_caption = st.columns([1, 1])
                
                with col_img:
                    st.subheader("📸 Optimized Image")
                    st.image(formatted_image, use_container_width=True)
                    
                    # Download button
                    st.markdown(
                        create_download_link(
                            formatted_image, 
                            f"{platform.lower()}_optimized.png", 
                            "image"
                        ), 
                        unsafe_allow_html=True
                    )
                
                with col_caption:
                    st.subheader("📝 Generated Caption")
                    st.text_area("Caption", ai_caption, height=150)
                    
                    st.markdown(
                        create_download_link(
                            ai_caption, 
                            "caption.txt"
                        ), 
                        unsafe_allow_html=True
                    )
                    
                    # PDF Report Button
                    post_data = {
                        "platform": platform,
                        "image": formatted_image,
                        "caption": ai_caption,
                        "engagement_score": engagement_score,
                        "metrics": predicted_metrics,
                        "recommendations": recommendations
                    }
                    pdf_data = generate_pdf_report(post_data)
                    b64_pdf = base64.b64encode(pdf_data).decode()
                    href_pdf = f'<a href="data:application/pdf;base64,{b64_pdf}" download="post_optimization_report.pdf">📄 Download PDF Report</a>'
                    st.markdown(href_pdf, unsafe_allow_html=True)
                
                # Metrics display
                st.subheader("📊 Engagement Prediction")
                
                metric_cols = st.columns(4)
                
                with metric_cols[0]:
                    st.metric(
                        "Engagement Score",
                        f"{engagement_score:.1f}%",
                        delta=f"±{10}%"
                    )
                
                with metric_cols[1]:
                    st.metric(
                        "Predicted Likes",
                        f"{predicted_metrics['likes']}",
                        delta=f"±{int(predicted_metrics['likes']*0.1)}"
                    )
                
                with metric_cols[2]:
                    st.metric(
                        "Predicted Shares",
                        f"{predicted_metrics['shares']}",
                        delta=f"±{int(predicted_metrics['shares']*0.1)}"
                    )
                
                with metric_cols[3]:
                    st.metric(
                        "Predicted Views",
                        f"{predicted_metrics['views']}",
                        delta=f"±{int(predicted_metrics['views']*0.1)}"
                    )
                
                # Recommendations
                st.subheader("💡 Actionable Recommendations")
                
                recommendations = []
                
                if hashtag_match < 5:
                    recommendations.append("🏷️ Tambah hashtag yang lebih relevan dengan trending topics untuk meningkatkan engagement +15%")
                
                if image_quality < 50:
                    recommendations.append("📸 Improve kualitas gambar (sharpness & contrast) untuk visual appeal lebih baik +10% views")
                
                if spam_risk > 20:
                    recommendations.append("⚠️ Reduce spam risk dengan mengurangi emoji berlebihan atau kata-kata promotional")
                
                if caption_optimality < 4:
                    recommendations.append(f"📝 Sesuaikan panjang caption ke range optimal untuk {platform} (+8% engagement)")
                
                if style_theme != "Dark Mode" and platform == "Instagram":
                    recommendations.append("🎨 Gunakan Dark Mode theme untuk Instagram story, terbukti +10% views")
                
                if not recommendations:
                    recommendations.append("✅ Post sudah optimal! Ready untuk dipublish.")
                
                for rec in recommendations:
                    st.info(rec)
                
                # Comparison
                st.subheader("📈 Optimization Impact")
                
                # Create comparison chart
                fig, ax = plt.subplots(figsize=(10, 4))
                
                categories = ['Non-Optimized', 'Optimized']
                baseline_score = engagement_score * 0.7  # Assume 30% improvement
                scores = [baseline_score, engagement_score]
                
                bars = ax.barh(categories, scores, color=['#e2e8f0', '#667eea'])
                ax.set_xlabel('Engagement Score (%)')
                ax.set_xlim(0, 100)
                ax.grid(axis='x', alpha=0.3)
                
                # Add value labels
                for i, (bar, score) in enumerate(zip(bars, scores)):
                    ax.text(score + 2, i, f'{score:.1f}%', va='center')
                
                plt.tight_layout()
                st.pyplot(fig)
                
                # Platform comparison
                st.subheader("🌐 Multi-Platform Projection")
                
                platforms_all = ["Twitter", "LinkedIn", "Instagram"]
                engagement_scores_all = []
                
                for p in platforms_all:
                    score = EngagementCalculator.calculate_engagement_score(
                        image_quality,
                        hashtag_match,
                        caption_optimality,
                        spam_risk,
                        p
                    )
                    engagement_scores_all.append(score)
                
                fig2, ax2 = plt.subplots(figsize=(10, 4))
                ax2.bar(platforms_all, engagement_scores_all, color=['#1DA1F2', '#0A66C2', '#E4405F'])
                ax2.set_ylabel('Predicted Engagement Score (%)')
                ax2.set_ylim(0, 100)
                ax2.grid(axis='y', alpha=0.3)
                
                plt.tight_layout()
                st.pyplot(fig2)
    
    with tab2:
        st.header("📊 Advanced Analytics & Scenario Simulation")
        
        st.info("💡 Feature ini untuk eksplorasi 'What-If' scenario dan optimasi strategy")
        
        # Scenario simulator
        st.subheader("🎮 What-If Scenario Simulator")
        
        sim_col1, sim_col2 = st.columns(2)
        
        with sim_col1:
            sim_platform = st.selectbox("Simulate Platform", ["Twitter", "LinkedIn", "Instagram"], key="sim_platform")
            sim_hashtag_count = st.slider("Jumlah Hashtag", 0, 15, 5, key="sim_hashtag")
            sim_image_quality = st.slider("Image Quality (%)", 0, 100, 70, key="sim_quality")
        
        with sim_col2:
            sim_caption_length = st.select_slider(
                "Caption Length",
                options=["short", "medium", "long"],
                value="medium",
                key="sim_caption"
            )
            sim_style = st.selectbox(
                "Style Theme",
                ["Dark Mode", "Minimalist", "Colorful", "Professional"],
                key="sim_style"
            )
        
        # Real-time calculation
        sim_hashtag_match = min(10, sim_hashtag_count)
        sim_caption_opt = 5 if sim_caption_length == "medium" else 3
        sim_spam_risk = 5 if sim_hashtag_count <= 10 else 20
        
        sim_engagement = EngagementCalculator.calculate_engagement_score(
            sim_image_quality,
            sim_hashtag_match,
            sim_caption_opt,
            sim_spam_risk,
            sim_platform
        )
        
        # Display real-time prediction
        st.metric(
            "Real-time Engagement Prediction",
            f"{sim_engagement:.1f}%",
            delta=f"{sim_engagement - 70:.1f}% vs benchmark"
        )
        
        # Threshold alerts
        if sim_engagement < 50:
            st.warning("⚠️ Warning: Engagement prediction di bawah 50%. Rekomendasi: Improve image quality atau tambah hashtag relevan.")
        elif sim_spam_risk > 20:
            st.warning("⚠️ High spam risk detected! Reduce jumlah hashtag atau kata-kata promotional.")
        else:
            st.success("✅ Post configuration optimal!")
        
        # Benchmark comparison
        st.subheader("📊 Benchmark Comparison")
        
        benchmark_data = {
            "Metric": ["Engagement Score", "Predicted Likes", "Predicted Shares", "Predicted Views"],
            "Your Post": [
                f"{sim_engagement:.1f}%",
                str(int(sim_engagement * 1.5)),
                str(int(sim_engagement * 0.3)),
                str(int(sim_engagement * 10))
            ],
            "Industry Average (2026)": ["70%", "105", "21", "700"],
            "Top 10% Posts": ["85%", "150", "35", "1200"]
        }
        
        df_benchmark = pd.DataFrame(benchmark_data)
        st.dataframe(df_benchmark, use_container_width=True)
        
        # Export analytics
        st.subheader("📥 Export Analytics Report")
        
        export_col1, export_col2, export_col3 = st.columns(3)
        
        with export_col1:
            if st.button("📄 Export to CSV"):
                csv = df_benchmark.to_csv(index=False)
                st.markdown(
                    create_download_link(csv, "analytics_report.csv"),
                    unsafe_allow_html=True
                )
        
        with export_col2:
            if st.button("📊 Export to Excel"):
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df_benchmark.to_excel(writer, index=False, sheet_name='Analytics')
                excel_data = output.getvalue()
                b64 = base64.b64encode(excel_data).decode()
                href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="analytics_report.xlsx">📥 Download Excel Report</a>'
                st.markdown(href, unsafe_allow_html=True)
        
        with export_col3:
            if st.button("📄 Export to PDF"):
                pdf_data = create_pdf_analytics_report(df_benchmark)
                b64_pdf = base64.b64encode(pdf_data).decode()
                href_pdf = f'<a href="data:application/pdf;base64,{b64_pdf}" download="analytics_report.pdf">📥 Download PDF Report</a>'
                st.markdown(href_pdf, unsafe_allow_html=True)
    
    with tab3:
        st.header("📁 Batch Processing")
        
        st.info("🚀 Upload multiple files sekaligus untuk batch optimization (max 10 files)")
        
        # Batch upload
        batch_files = st.file_uploader(
            "Upload Multiple Screenshots",
            type=['png', 'jpg', 'jpeg'],
            accept_multiple_files=True,
            help="Upload hingga 10 files untuk batch processing"
        )
        
        if batch_files:
            if len(batch_files) > 10:
                st.error("❌ Maximum 10 files allowed untuk batch processing")
            else:
                st.success(f"✅ {len(batch_files)} files uploaded")
                
                # Batch settings
                batch_col1, batch_col2 = st.columns(2)
                
                with batch_col1:
                    batch_platform = st.selectbox("Platform untuk semua files", ["Twitter", "LinkedIn", "Instagram"], key="batch_platform")
                    batch_style = st.selectbox("Style Theme", ["Dark Mode", "Minimalist", "Colorful", "Professional"], key="batch_style")
                
                with batch_col2:
                    batch_caption = st.radio("Caption Length", ["short", "medium", "long"], key="batch_caption", horizontal=True)
                    batch_hashtags = st.text_input("Common Hashtags (comma separated)", "content,creator,marketing", key="batch_hashtags")
                
                if st.button("🚀 Process Batch", type="primary"):
                    with st.spinner(f"Processing {len(batch_files)} files..."):
                        
                        results = []
                        progress_bar = st.progress(0)
                        
                        for idx, file in enumerate(batch_files):
                            # Process each file
                            image = Image.open(file)
                            formatted = format_image_for_platform(image, batch_platform, batch_style)
                            
                            # Calculate metrics
                            quality = EngagementCalculator.calculate_image_quality(image)
                            keywords = [k.strip() for k in batch_hashtags.split(',')]
                            trending = get_trending_hashtags(batch_platform)
                            hashtag_match = EngagementCalculator.calculate_hashtag_match(keywords, trending)
                            
                            # Generate caption
                            caption = generate_ai_caption(
                                "Optimized content untuk engagement maksimal",
                                batch_platform,
                                batch_caption,
                                keywords
                            )
                            
                            caption_opt = EngagementCalculator.calculate_caption_optimality(caption, batch_caption)
                            spam_risk = EngagementCalculator.detect_spam_risk(caption, keywords)
                            
                            engagement = EngagementCalculator.calculate_engagement_score(
                                quality, hashtag_match, caption_opt, spam_risk, batch_platform
                            )
                            
                            results.append({
                                "File": file.name,
                                "Engagement Score": f"{engagement:.1f}%",
                                "Image Quality": f"{quality:.1f}",
                                "Spam Risk": f"{spam_risk:.1f}%",
                                "Status": "✅ Processed"
                            })
                            
                            # Update progress
                            progress_bar.progress((idx + 1) / len(batch_files))
                        
                        # Display results
                        st.success("🎉 Batch processing completed!")
                        
                        df_results = pd.DataFrame(results)
                        st.dataframe(df_results, use_container_width=True)
                        
                        # Summary statistics
                        st.subheader("📊 Batch Summary")
                        
                        summary_cols = st.columns(3)
                        
                        with summary_cols[0]:
                            avg_engagement = df_results["Engagement Score"].str.rstrip('%').astype(float).mean()
                            st.metric("Average Engagement", f"{avg_engagement:.1f}%")
                        
                        with summary_cols[1]:
                            avg_quality = df_results["Image Quality"].astype(float).mean()
                            st.metric("Average Image Quality", f"{avg_quality:.1f}")
                        
                        with summary_cols[2]:
                            st.metric("Total Files Processed", len(batch_files))
                        
                        # Export batch results
                        if st.button("📥 Export Batch Results"):
                            csv = df_results.to_csv(index=False)
                            st.markdown(
                                create_download_link(csv, "batch_results.csv"),
                                unsafe_allow_html=True
                            )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div class="footer">
        <p><strong>Created by Ary HH</strong> (aryhharyanto@proton.me)</p>
        <p>Screenshot to Social Post Generator Optimizer Indonesia</p>
        <p style="font-size: 0.8rem; color: #a0aec0;">
            © 2026 - Micro SaaS untuk Content Creation Optimization<br>
            Not open-source | Proprietary Software
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
