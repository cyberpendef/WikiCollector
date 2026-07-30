"""AI Semantic Filtering module for WikiCollector.

This module provides offline NLP capabilities using `sentence-transformers` 
to compute the semantic similarity between an article and a target domain.
This prevents downloading irrelevant articles that share ambiguous categories.
"""

from typing import Dict, Any, List
import logging

try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    SentenceTransformer = None
    cosine_similarity = None

logger = logging.getLogger(__name__)


class SemanticFilter:
    """Filters Wikipedia articles using semantic embeddings.
    
    Loads a local embedding model to vectorize the root category concept
    and article extracts, then calculates the cosine similarity to determine
    relevance.
    """
    
    def __init__(self, model_name: str = "nomic-ai/nomic-embed-text-v1.5") -> None:
        """Initializes the semantic filter with a specified model.
        
        Args:
            model_name: The name of the sentence-transformers model. 
                        Defaults to a small, fast, highly effective offline model.
        """
        # 🏛️ CONCEPT: We use dependency injection and fallback handling here.
        # If the user hasn't installed the heavy AI libraries, we fail gracefully.
        if SentenceTransformer is None:
            raise ImportError(
                "The 'sentence-transformers' and 'scikit-learn' packages are required "
                "for the AI filtering feature. Please install them."
            )
            
        logger.info(f"Loading local NLP model: {model_name}. This may take a moment...")
        # 🏛️ CONCEPT: The SentenceTransformer model downloads weights once to a local cache,
        # then runs entirely offline in subsequent runs.
        self.model = SentenceTransformer(model_name)
        
    def filter_articles(
        self, 
        target_concept: str, 
        articles: List[str], 
        metadata: Dict[str, Dict[str, Any]], 
        threshold: float = 0.3
    ) -> List[str]:
        """Filters articles based on semantic similarity to the target concept.
        
        Args:
            target_concept: The domain topic (e.g., 'Cybersecurity').
            articles: List of article titles to filter.
            metadata: Dictionary containing article extracts.
            threshold: Minimum cosine similarity score (0.0 to 1.0) required to keep an article.
            
        Returns:
            A list of article titles that meet or exceed the relevance threshold.
        """
        if not articles:
            return []
            
        logger.info(f"Computing embeddings for {len(articles)} articles against concept '{target_concept}'")
        
        # 1. Embed the target concept (e.g., "Cybersecurity")
        concept_embedding = self.model.encode([target_concept])
        
        # 2. Extract texts to embed for each article
        # We use a combination of title and excerpt for better context
        texts_to_embed = []
        valid_articles = []
        
        for title in articles:
            meta = metadata.get(title, {})
            extract = meta.get("extract", "")
            
            # If we don't have an extract, we use the title twice for weight
            if not extract:
                text = f"{title}. {title}."
            else:
                text = f"{title}. {extract}"
                
            texts_to_embed.append(text)
            valid_articles.append(title)
            
        # 3. Compute embeddings for all articles at once (batching for speed)
        article_embeddings = self.model.encode(texts_to_embed)
        
        # 4. Compute cosine similarities
        # 🏛️ CONCEPT: Cosine similarity measures the angle between two vectors in multi-dimensional space.
        # 1.0 means perfectly aligned (same meaning), 0.0 means orthogonal (unrelated).
        similarities = cosine_similarity(concept_embedding, article_embeddings)[0]
        
        # 5. Filter based on the threshold
        filtered_articles = []
        for i, score in enumerate(similarities):
            # We store the score in the metadata so we can display it later
            metadata[valid_articles[i]]["ai_relevance"] = float(score)
            
            if score >= threshold:
                filtered_articles.append(valid_articles[i])
                
        logger.info(f"AI Filtering kept {len(filtered_articles)} out of {len(articles)} articles (threshold={threshold}).")
        return filtered_articles
