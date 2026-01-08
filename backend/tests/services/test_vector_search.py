"""
Test VectorSearchService with real client queries
"""
import sys
sys.path.insert(0, r'c:\Users\lerrxwsb\Desktop\tuke\tim-proj\hr-bot')

from backend.database.session import get_session
from backend.database.repositories.chunk_repo import ChunkRepo
from backend.services.vector_search import VectorSearchService
from backend.services.embeddings import generate_embedding_as_list

print("=" * 80)
print("🧪 VECTOR SEARCH SERVICE TEST")
print("=" * 80)

session = next(get_session())
chunk_repo = ChunkRepo()
vector_search = VectorSearchService(chunk_repo)

# Real client queries
queries = [
    "Скільки днів відпустки я маю на рік?",
    "Чи можна працювати віддалено і скільки днів?",
    "Які benefits надає компанія?",
    "Чи є страховка?",
    "Скільки грошей на навчання?",
    "Як подати заявку на відпустку?",
]

for i, query in enumerate(queries, 1):
    print(f"\n📝 Query #{i}: '{query}'")
    
    # Generate embedding
    embedding = generate_embedding_as_list(query)
    print(f"   Embedding: {len(embedding)} dimensions")
    
    # Search using VectorSearchService
    try:
        results = vector_search.search(
            session,
            query_embedding=embedding,
            top_k=3
        )
        
        print(f"   Results: {len(results)}")
        for j, (chunk, score) in enumerate(results, 1):
            print(f"   [{j}] Score: {score:.4f} | Chunk #{chunk.id}")
            print(f"       Text: {chunk.text[:100]}...")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()

session.close()

print("\n" + "=" * 80)
print("✅ TEST COMPLETE")
print("=" * 80)
