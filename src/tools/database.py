import os
from langchain_core.tools import tool

@tool
def search_supabase_vector_db(query: str) -> str:
    """
    Search the internal Medical Supabase database for authoritative medical context, 
    clinical guidelines, and medical product dosages.
    """
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", os.environ.get("SUPABASE_KEY"))
    
    if not url or not key:
        return "Error: SUPABASE_URL or SUPABASE_KEY environment variables not set. Cannot access internal database."
        
    try:
        from supabase import create_client, Client
        from langchain_openai import OpenAIEmbeddings
        
        supabase: Client = create_client(url, key)
        embeddings = OpenAIEmbeddings()
        query_vector = embeddings.embed_query(query)
        
        # Use match_documents RPC function with vector similarity search
        response = supabase.rpc(
            'match_documents', 
            {'query_embedding': query_vector, 'match_threshold': 0.78, 'match_count': 5}
        ).execute()
        
        if response.data:
            results = []
            for item in response.data:
                content = item.get('content', '')
                metadata = item.get('metadata', {})
                source = metadata.get('source', 'Unknown Document')
                results.append(f"[Source: {source}]\n{content}")
            return "\n\n---\n\n".join(results)
            
        return "No relevant documents found in the Supabase Vector Database."
    except Exception as e:
        return f"Database Error: {str(e)}"
