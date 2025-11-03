import os
import sys

# Set up the correct path to import from your project
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app import Register, RegisterSightingMatch, Sighting, app, db
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


def prepare_register_text(entry):
    fields = [
        entry.first_name,
        entry.last_name,
        entry.gender,
        str(entry.age) if entry.age else "",
        entry.description,
        entry.last_seen_date,
        entry.last_seen_time,
        entry.last_seen_location
    ]
    return " ".join(f for f in fields if f).lower()

def prepare_sighting_text(entry):
    fields = [
        entry.person_name,
        str(entry.sighting_datetime),
        entry.location,
        entry.description
    ]
    return " ".join(f for f in fields if f).lower()

def compute_and_store_matches():
    with app.app_context():
        registers = Register.query.all()
        sightings = Sighting.query.all()

        if not registers or not sightings:
            print("No data found.")
            return

        register_texts = [prepare_register_text(r) for r in registers]
        sighting_texts = [prepare_sighting_text(s) for s in sightings]

        model = SentenceTransformer('all-MiniLM-L6-v2')
        register_embeddings = model.encode(register_texts)
        sighting_embeddings = model.encode(sighting_texts)

        # Load existing matches (already present in table)
        existing_matches = {(m.register_id, m.sighting_id): m for m in RegisterSightingMatch.query.all()}

        new_matches = []
        update_count = 0

        for i, reg_emb in enumerate(register_embeddings):
            similarities = cosine_similarity([reg_emb], sighting_embeddings)[0]
            top_indices = similarities.argsort()[-3:][::-1]  # Top 3 matches

            register_id = registers[i].id

            for idx in top_indices:
                sighting_id = sightings[idx].id
                similarity_score = similarities[idx]

                # Only save matches with similarity greater than 50%
                if similarity_score >= 0.5:
                    key = (register_id, sighting_id)

                    if key in existing_matches:
                        # Update existing match
                        match = existing_matches[key]
                        match.similarity_score = float(similarity_score)
                        update_count += 1
                    else:
                        # Insert new match
                        match = RegisterSightingMatch(
                            register_id=register_id,
                            sighting_id=sighting_id,
                            similarity_score=float(similarity_score)
                        )
                        new_matches.append(match)

        if new_matches:
            db.session.bulk_save_objects(new_matches)
        
        db.session.commit()

        print(f"Inserted {len(new_matches)} new matches.")
        print(f"Updated {update_count} existing matches.")


if __name__ == "__main__":
    compute_and_store_matches()
