"""
Streamlit Web Application for Fake News Detection

This app provides an interactive interface for:
- Inputting news articles
- Getting predictions with confidence scores
- Viewing explanations (top features)
- Supporting multiple languages (English, Arabic, Arabizi)
"""

import streamlit as st
import sys
import os

# Add src to path
sys.path.append(os.path.abspath('../'))

import pandas as pd
import numpy as np
from src.io.artifacts import load_model, load_vectorizer
from src.preprocessing.english_cleaner import clean_text
from src.preprocessing.arabizi_transliterator import is_arabizi, preprocess_multilingual

# Page configuration
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
    }
    .fake-news {
        background-color: #ffebee;
        color: #c62828;
        border: 3px solid #c62828;
    }
    .real-news {
        background-color: #e8f5e9;
        color: #2e7d32;
        border: 3px solid #2e7d32;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_artifacts():
    """Load trained model and vectorizer"""
    try:
        model = load_model('best_model', artifacts_dir='../artifacts/')
        vectorizer = load_vectorizer('tfidf_vectorizer', artifacts_dir='../artifacts/')
        return model, vectorizer
    except Exception as e:
        st.error(f"Error loading model artifacts: {e}")
        st.info("Please run notebook 04 to train and save models first.")
        return None, None


def predict_article(text, model, vectorizer):
    """Make prediction on input text"""
    # Preprocess
    if is_arabizi(text):
        st.info("🔄 Arabizi detected - transliterating to Arabic...")
        text = preprocess_multilingual(text)
    
    cleaned_text = clean_text(text)
    
    # Vectorize
    X = vectorizer.transform([cleaned_text])
    
    # Predict
    prediction = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]
    
    return prediction, probabilities, cleaned_text


def get_top_features(vectorizer, model, n_features=10):
    """Extract top influential features"""
    try:
        # Get feature names
        feature_names = vectorizer.get_feature_names_out()
        
        # Get coefficients (for linear models)
        if hasattr(model, 'coef_'):
            coef = model.coef_[0]
        elif hasattr(model, 'named_steps'):
            # For pipelines
            classifier = model.named_steps.get('classifier', model)
            if hasattr(classifier, 'coef_'):
                coef = classifier.coef_[0]
            else:
                return None
        else:
            return None
        
        # Get top positive and negative features
        top_positive_idx = np.argsort(coef)[-n_features:][::-1]
        top_negative_idx = np.argsort(coef)[:n_features]
        
        top_positive = [(feature_names[i], coef[i]) for i in top_positive_idx]
        top_negative = [(feature_names[i], coef[i]) for i in top_negative_idx]
        
        return {
            'fake_indicators': top_positive,
            'real_indicators': [(f, abs(w)) for f, w in top_negative]
        }
    except Exception as e:
        st.warning(f"Could not extract feature importance: {e}")
        return None


def main():
    # Header
    st.markdown('<p class="main-header">🔍 Fake News Detector</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        This application uses machine learning to detect fake news articles.
        
        **Features:**
        - Multi-language support
        - Confidence scores
        - Feature explanations
        - Real-time predictions
        
        **Models:**
        - Logistic Regression
        - Support Vector Machines
        - TF-IDF vectorization
        """)
        
        st.header("📊 Model Info")
        model_info = st.empty()
        
        st.header("⚙️ Settings")
        show_preprocessing = st.checkbox("Show preprocessing", value=False)
        show_features = st.checkbox("Show top features", value=True)
    
    # Load model
    with st.spinner("Loading model..."):
        model, vectorizer = load_artifacts()
    
    if model is None or vectorizer is None:
        st.error("❌ Model not found. Please train the model first using notebook 04.")
        st.stop()
    
    st.success("✅ Model loaded successfully!")
    
    # Display model info in sidebar
    with model_info:
        st.metric("Model Type", type(model).__name__)
    
    # Main input
    st.header("📝 Enter Article Text")
    
    # Text input options
    input_method = st.radio("Input method:", ["Type/Paste", "Example Articles"])
    
    if input_method == "Example Articles":
        examples = {
            "Example 1 - Real News": "The president announced new economic policies during a press conference at the White House today. Experts say the measures could help reduce inflation.",
            "Example 2 - Suspicious": "BREAKING: You won't believe what happened next! This one weird trick will change everything! Doctors hate it!",
            "Example 3 - Arabic": "الرئيس يعلن عن سياسات اقتصادية جديدة",
            "Example 4 - Arabizi": "marhaba, had l article 3la siya9a"
        }
        selected_example = st.selectbox("Choose an example:", list(examples.keys()))
        article_text = st.text_area("Article text:", examples[selected_example], height=200)
    else:
        article_text = st.text_area(
            "Paste your article here:",
            placeholder="Enter the article text you want to verify...",
            height=200
        )
    
    # Predict button
    if st.button("🔍 Analyze Article", type="primary"):
        if not article_text or len(article_text.strip()) < 10:
            st.warning("⚠️ Please enter at least 10 characters of text.")
        else:
            with st.spinner("Analyzing..."):
                # Make prediction
                prediction, probabilities, cleaned_text = predict_article(
                    article_text, model, vectorizer
                )
                
                # Display preprocessing if requested
                if show_preprocessing:
                    with st.expander("🔧 Preprocessing Output"):
                        st.text_area("Cleaned text:", cleaned_text, height=150)
                
                # Display results
                st.markdown("## 📊 Analysis Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric(
                        "Prediction",
                        "FAKE NEWS" if prediction == 1 else "REAL NEWS",
                        delta="High Risk" if prediction == 1 else "Low Risk"
                    )
                
                with col2:
                    confidence = max(probabilities) * 100
                    st.metric("Confidence", f"{confidence:.1f}%")
                
                # Prediction box
                if prediction == 1:
                    st.markdown(
                        f'<div class="prediction-box fake-news">🚨 FAKE NEWS DETECTED</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="prediction-box real-news">✅ APPEARS CREDIBLE</div>',
                        unsafe_allow_html=True
                    )
                
                # Probability distribution
                st.markdown("### Probability Distribution")
                prob_df = pd.DataFrame({
                    'Class': ['Real News', 'Fake News'],
                    'Probability': probabilities
                })
                
                fig, ax = plt.subplots(figsize=(8, 4))
                colors = ['#2e7d32', '#c62828']
                ax.barh(prob_df['Class'], prob_df['Probability'], color=colors, alpha=0.7)
                ax.set_xlabel('Probability')
                ax.set_xlim(0, 1)
                for i, v in enumerate(prob_df['Probability']):
                    ax.text(v + 0.02, i, f'{v:.2%}', va='center', fontweight='bold')
                plt.tight_layout()
                st.pyplot(fig)
                
                # Feature importance
                if show_features:
                    st.markdown("### 🔑 Key Features")
                    features = get_top_features(vectorizer, model, n_features=10)
                    
                    if features:
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**Top Fake News Indicators:**")
                            for word, weight in features['fake_indicators'][:5]:
                                st.markdown(f"- `{word}` ({weight:.3f})")
                        
                        with col2:
                            st.markdown("**Top Real News Indicators:**")
                            for word, weight in features['real_indicators'][:5]:
                                st.markdown(f"- `{word}` ({weight:.3f})")
                
                # Disclaimer
                st.markdown("---")
                st.info("""
                ⚠️ **Disclaimer**: This is an automated analysis tool and should not be the sole basis 
                for determining credibility. Always verify information from multiple reliable sources.
                """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>Fake News Detection System | National Hackathon December 2025</p>
        <p>Built with ❤️ using Python, scikit-learn, and Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    # Import matplotlib for plotting
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    
    main()
