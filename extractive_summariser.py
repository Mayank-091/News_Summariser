import re
import numpy as np
import networkx as nx

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ingestion.url_text_extractor import extract_text


# ==========================================
# 1. SPLIT ARTICLE INTO SENTENCES
# ==========================================

def split_sentences(article_text):

    sentences = re.split(
        r'(?<=[.!?])\s+',
        article_text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.split()) >= 5
    ]


# ==========================================
# 2. CLEAN SENTENCES
# ==========================================

def clean_sentences(article_text, heading=None):

    sentences = split_sentences(article_text)

    cleaned = []

    unwanted_phrases = [
        "also read",
        "advertisement",
        "subscribe now",
        "click here",
        "read more",
        "related stories",
        "related articles",
        "follow us",
        "about the author",
        "author profile",
        "what is the case about"
    ]

    heading_words = set()

    if heading:
        heading_words = set(
            re.findall(
                r'\b[a-z0-9]+\b',
                heading.lower()
            )
        )

    for sentence in sentences:

        sentence = sentence.strip()
        sentence_lower = sentence.lower()

        if len(sentence.split()) < 5:
            continue

        # Remove exact headline
        if heading and sentence_lower == heading.lower():
            continue

        # Remove sentences closely repeating headline
        sentence_words = set(
            re.findall(
                r'\b[a-z0-9]+\b',
                sentence_lower
            )
        )

        if heading_words and sentence_words:

            overlap = (
                len(heading_words & sentence_words)
                / len(heading_words)
            )

            if overlap >= 0.75:
                continue

        # Remove website boilerplate
        if any(
            phrase in sentence_lower
            for phrase in unwanted_phrases
        ):
            continue

        # Remove short question-style headings
        if (
            sentence.endswith("?")
            and len(sentence.split()) <= 10
        ):
            continue

        cleaned.append(sentence)

    return cleaned


# ==========================================
# 3. REMOVE DUPLICATE SENTENCES
# ==========================================

def remove_duplicates(sentences, threshold=0.85):

    if len(sentences) <= 1:
        return sentences

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform(sentences)

    similarity_matrix = cosine_similarity(vectors)

    selected_indices = []

    for i in range(len(sentences)):

        duplicate = False

        for j in selected_indices:

            if similarity_matrix[i][j] >= threshold:
                duplicate = True
                break

        if not duplicate:
            selected_indices.append(i)

    return [
        sentences[i]
        for i in selected_indices
    ]


# ==========================================
# 4. CALCULATE TEXTRANK SCORES
# ==========================================

def calculate_textrank(sentences, similarity_matrix):

    if len(sentences) == 1:
        return np.array([1.0])

    similarity_matrix = similarity_matrix.copy()

    np.fill_diagonal(similarity_matrix, 0)

    graph = nx.from_numpy_array(similarity_matrix)

    scores = nx.pagerank(graph)

    return np.array([
        scores[i]
        for i in range(len(sentences))
    ])


# ==========================================
# 5. CALCULATE POSITION SCORES
# ==========================================

def calculate_position_scores(total_sentences):

    if total_sentences == 1:
        return np.array([1.0])

    scores = []

    for i in range(total_sentences):

        position = i / (total_sentences - 1)

        distance = min(position, 1 - position)

        score = 1 - distance

        scores.append(score)

    return np.array(scores)


# ==========================================
# 6. CALCULATE IMPORTANCE
# ==========================================

def calculate_importance(sentences, similarity_matrix):

    textrank_scores = calculate_textrank(
        sentences,
        similarity_matrix
    )

    position_scores = calculate_position_scores(
        len(sentences)
    )

    # Normalize TextRank scores
    if np.max(textrank_scores) != np.min(textrank_scores):

        textrank_scores = (
            (textrank_scores - np.min(textrank_scores))
            /
            (np.max(textrank_scores) - np.min(textrank_scores))
        )

    # Normalize position scores
    if np.max(position_scores) != np.min(position_scores):

        position_scores = (
            (position_scores - np.min(position_scores))
            /
            (np.max(position_scores) - np.min(position_scores))
        )

    # Combined importance
    importance_scores = (
        0.75 * textrank_scores
        +
        0.25 * position_scores
    )

    return importance_scores


# ==========================================
# 7. MMR SENTENCE SELECTION
# ==========================================

def select_sentences(
    sentences,
    importance_scores,
    similarity_matrix,
    num_sentences=7,
    lambda_param=0.7
):

    selected_indices = []

    number_to_select = min(
        num_sentences,
        len(sentences)
    )

    while len(selected_indices) < number_to_select:

        best_index = None
        best_score = float("-inf")

        for i in range(len(sentences)):

            if i in selected_indices:
                continue

            relevance = importance_scores[i]

            if selected_indices:

                redundancy = max(
                    similarity_matrix[i][j]
                    for j in selected_indices
                )

            else:
                redundancy = 0

            mmr_score = (
                lambda_param * relevance
                -
                (1 - lambda_param) * redundancy
            )

            if mmr_score > best_score:

                best_score = mmr_score
                best_index = i

        if best_index is None:
            break

        selected_indices.append(best_index)

    # Restore original article order
    selected_indices.sort()

    return [
        sentences[i]
        for i in selected_indices
    ]


# ==========================================
# 8. GENERATE SUMMARY
# ==========================================

def summarize_text(
    article_text,
    heading=None,
    num_sentences=7
):

    if not article_text or not article_text.strip():

        print("No article text available.")
        return None

    # Preprocessing
    sentences = clean_sentences(
        article_text,
        heading
    )

    if not sentences:
        return None

    # Remove duplicates
    sentences = remove_duplicates(
        sentences,
        threshold=0.85
    )

    if not sentences:
        return None

    if len(sentences) <= num_sentences:
        return " ".join(sentences)

    # TF-IDF vectorization
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    sentence_vectors = vectorizer.fit_transform(sentences)

    similarity_matrix = cosine_similarity(
        sentence_vectors
    )

    # Calculate importance
    importance_scores = calculate_importance(
        sentences,
        similarity_matrix
    )

    # MMR selection
    summary_sentences = select_sentences(
        sentences,
        importance_scores,
        similarity_matrix,
        num_sentences=num_sentences,
        lambda_param=0.7
    )

    return " ".join(summary_sentences)


# ==========================================
# 9. INITIALIZE SUMMARIZATION
# ==========================================

def initialize_summarization():

    heading, first_image, extracted_text = extract_text()

    if not extracted_text:

        print("Article extraction failed.")
        return None

    summary = summarize_text(
        extracted_text,
        heading=heading,
        num_sentences=7
    )

    print("\n" + "=" * 60)
    print("EXTRACTIVE NEWS SUMMARY")
    print("=" * 60)

    print("\nHeadline:")
    print(heading)

    print("\nSummary:")
    print(summary)

    print("\nMain Image:")
    print(first_image)

    return {
        "heading": heading,
        "image": first_image,
        "summary": summary
    }


# ==========================================
# 10. MAIN
# ==========================================

if __name__ == "__main__":

    initialize_summarization()
