
# 📰 News Summariser

An AI-powered news summarisation application that extracts content from online news articles and generates concise summaries using extractive text summarisation.

News Summariser takes a news article URL, extracts its headline, main image and article content, and presents a shorter version of the article while preserving its original meaning.

## ✨ Features

- **URL-Based Input:** Submit a news article URL to get started.
- **Headline Extraction:** Automatically extracts the article headline.
- **Image Extraction:** Retrieves the main image associated with the article.
- **Extractive Summarisation:** Identifies and selects important sentences from the original article.
- **Duplicate Removal:** Reduces repetitive information in the extracted content.
- **Original Source:** Provides a direct link to the full article.
- **Interactive Web Interface:** Built using Streamlit with a loading indicator during processing.

## ⚙️ How It Works

The application follows a simple processing pipeline:

1. **URL Input:** The user submits a news article URL.
2. **Content Extraction:** The application fetches the webpage and extracts its headline, image and article text.
3. **Text Preprocessing:** The extracted content is cleaned and divided into sentences.
4. **Sentence Ranking:** TF-IDF and TextRank are used to identify important sentences.
5. **Sentence Selection:** Maximal Marginal Relevance (MMR) helps balance relevance and reduce redundancy.
6. **Summary Generation:** Selected sentences are arranged in their original article order.
7. **Result Display:** The headline, image, generated summary and original article link are displayed.

## 🧠 Summarisation Approach

This project currently uses **extractive text summarisation**.

Instead of generating new sentences, the system selects important sentences directly from the original article.

The summarisation pipeline uses:

| Technique | Purpose |
|---|---|
| TF-IDF | Converts sentences into numerical representations |
| Cosine Similarity | Measures similarity between sentences |
| TextRank | Ranks sentences based on their relationships |
| Position Scoring | Considers sentence position within the article |
| Maximal Marginal Relevance (MMR) | Balances relevance and redundancy |

The selected sentences are returned in their original order to maintain the flow of the article.

## 🛠️ Tech Stack

**Programming Language**
- Python

**Libraries and Frameworks**
- Streamlit – Web application interface
- Trafilatura – Webpage content extraction
- BeautifulSoup – HTML parsing and fallback extraction
- Scikit-learn – TF-IDF and cosine similarity
- NetworkX – TextRank implementation
- NumPy – Numerical computations

## 📁 Project Structure

```text
News_Summariser/
│
├── app.py
├── extractive_summariser.py
├── requirements.txt
│
├── ingestion/
│   └── url_text_extractor.py
│
└── data/
    └── input/
        └── link.txt
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Mayank-091/News_Summariser.git
```

### 2. Navigate to the project directory

```bash
cd News_Summariser
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## ☁️ Deployment

The application can be deployed using Streamlit Community Cloud.

1. Push the project to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select the `News_Summariser` repository.
5. Set the main file path to `app.py`.
6. Deploy the application.

## ⚠️ Limitations

- Article extraction depends on the structure and accessibility of the source website.
- Some websites may restrict automated content extraction.
- Extractive summaries may contain less natural transitions between sentences.
- The quality of the summary depends on the quality of the extracted article text.
- The application may not work with every news website.

## 🔮 Future Improvements

- Improve sentence ranking and redundancy handling.
- Enhance article extraction across different news websites.
- Improve the user interface and overall user experience.
- Explore additional summarisation techniques.

## 👨‍💻 Author

**Mayank**

B.E. – Artificial Intelligence and Machine Learning

GitHub: [@Mayank-091](https://github.com/Mayank-091)

---

If you find this project interesting, consider giving the repository a ⭐!
