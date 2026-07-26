"""
Database Cleanup Script

This script fixes the database to align with YOLO model training:
1. Removes unused diseases (not in model training)
2. Merges duplicate diseases
3. Updates detection records to use correct disease IDs
4. Reports all changes made

Run this ONCE after fixing init_db.py and detection.py
"""

from app.database import SessionLocal
from app.models import Disease, Detection, DiseaseCategory
from sqlalchemy import func

def cleanup_database():
    """Clean up database to match model training"""
    db = SessionLocal()
    
    try:
        print("=" * 70)
        print("🧹 Database Cleanup Script")
        print("=" * 70)
        print()
        
        # Step 1: Show current state
        print("📊 Current Database State:")
        print("-" * 70)
        
        diseases = db.query(Disease).all()
        print(f"\nTotal Diseases: {len(diseases)}")
        for disease in diseases:
            detection_count = db.query(Detection).filter(Detection.disease_id == disease.id).count()
            print(f"  ID {disease.id:2d}: {disease.disease_name:25s} ({disease.category.category_name:12s}) - {detection_count} detections")
        
        # Step 2: Identify diseases to keep (model training classes)
        print("\n" + "=" * 70)
        print("🎯 Target: Keep Only Model-Trained Diseases")
        print("=" * 70)
        
        # Model classes: ['Blight', 'Common rust', 'Gray Leaf Spot', 'Healthy']
        KEEP_DISEASES = {
            "Blight": None,
            "Common Rust": None,  # Uppercase R (database standard)
            "Gray Leaf Spot": None,
            "Healthy": None
        }
        
        # Find correct disease IDs
        for disease_name in KEEP_DISEASES.keys():
            disease = db.query(Disease).filter(Disease.disease_name == disease_name).first()
            if disease:
                KEEP_DISEASES[disease_name] = disease.id
                print(f"✓ Keep: {disease_name:20s} (ID: {disease.id})")
            else:
                print(f"✗ Missing: {disease_name:20s} (will be kept from auto-created)")
        
        # Step 3: Handle duplicates - merge "Common rust" (lowercase) into "Common Rust"
        print("\n" + "=" * 70)
        print("🔄 Merging Duplicate Diseases")
        print("=" * 70)
        
        # Find duplicate "Common rust" (lowercase, likely ID 10)
        common_rust_lower = db.query(Disease).filter(
            Disease.disease_name == "Common rust"
        ).first()
        
        common_rust_upper = db.query(Disease).filter(
            Disease.disease_name == "Common Rust"
        ).first()
        
        if common_rust_lower and common_rust_upper:
            print(f"\n📌 Found duplicate:")
            print(f"   Original: ID {common_rust_upper.id} 'Common Rust' (keep)")
            print(f"   Duplicate: ID {common_rust_lower.id} 'Common rust' (merge)")
            
            # Update all detections pointing to lowercase version
            detections_to_update = db.query(Detection).filter(
                Detection.disease_id == common_rust_lower.id
            ).all()
            
            if detections_to_update:
                print(f"\n   Updating {len(detections_to_update)} detection(s) to use ID {common_rust_upper.id}")
                for detection in detections_to_update:
                    detection.disease_id = common_rust_upper.id
                db.commit()
                print("   ✓ Detections updated")
            
            # Delete duplicate disease
            db.delete(common_rust_lower)
            db.commit()
            print(f"   ✓ Deleted duplicate disease ID {common_rust_lower.id}")
        
        elif common_rust_lower and not common_rust_upper:
            # Only lowercase exists, rename it
            print(f"\n📌 Renaming 'Common rust' → 'Common Rust'")
            common_rust_lower.disease_name = "Common Rust"
            db.commit()
            KEEP_DISEASES["Common Rust"] = common_rust_lower.id
            print(f"   ✓ Disease ID {common_rust_lower.id} renamed")
        
        # Step 4: Handle "Blight" - might be auto-created as ID 9
        blight = db.query(Disease).filter(Disease.disease_name == "Blight").first()
        if blight:
            print(f"\n📌 Found 'Blight': ID {blight.id}")
            KEEP_DISEASES["Blight"] = blight.id
            
            # Update category to Fungal if it's Unclassified
            if blight.category.category_name == "Unclassified":
                fungal_cat = db.query(DiseaseCategory).filter(
                    DiseaseCategory.category_name == "Fungal"
                ).first()
                if fungal_cat:
                    blight.category_id = fungal_cat.id
                    blight.scientific_name = "Exserohilum turcicum / Bipolaris spp."
                    blight.description = "General leaf blight causing gray-green to tan lesions on maize leaves"
                    blight.symptoms = "Elongated lesions on leaves, may cause premature leaf death"
                    blight.treatment = "Apply fungicides at early stages; remove infected debris"
                    blight.prevention = "Use resistant varieties; ensure proper field sanitation and crop rotation"
                    db.commit()
                    print(f"   ✓ Updated disease info and moved to Fungal category")
        
        # Step 5: Remove unused diseases
        print("\n" + "=" * 70)
        print("🗑️  Removing Unused Diseases")
        print("=" * 70)
        
        keep_ids = [id for id in KEEP_DISEASES.values() if id is not None]
        
        diseases_to_remove = db.query(Disease).filter(
            ~Disease.id.in_(keep_ids)
        ).all()
        
        if diseases_to_remove:
            print(f"\nFound {len(diseases_to_remove)} disease(s) to remove:")
            for disease in diseases_to_remove:
                detection_count = db.query(Detection).filter(Detection.disease_id == disease.id).count()
                
                if detection_count > 0:
                    print(f"   ⚠️  ID {disease.id}: {disease.disease_name} - Has {detection_count} detection(s), skipping")
                else:
                    print(f"   ✓ ID {disease.id}: {disease.disease_name} - No detections, removing")
                    db.delete(disease)
            
            db.commit()
            print("\n✓ Cleanup completed")
        else:
            print("\n✓ No unused diseases to remove")
        
        # Step 6: Final state
        print("\n" + "=" * 70)
        print("📊 Final Database State:")
        print("=" * 70)
        
        diseases = db.query(Disease).all()
        print(f"\nTotal Diseases: {len(diseases)}")
        for disease in diseases:
            detection_count = db.query(Detection).filter(Detection.disease_id == disease.id).count()
            print(f"  ID {disease.id:2d}: {disease.disease_name:25s} ({disease.category.category_name:12s}) - {detection_count} detections")
        
        # Step 7: Verification
        print("\n" + "=" * 70)
        print("✅ Verification")
        print("=" * 70)
        
        model_classes = ["Blight", "Common Rust", "Gray Leaf Spot", "Healthy"]
        print("\nModel Classes vs Database:")
        for class_name in model_classes:
            disease = db.query(Disease).filter(Disease.disease_name == class_name).first()
            if disease:
                print(f"  ✓ {class_name:20s} → ID {disease.id} ({disease.category.category_name})")
            else:
                print(f"  ✗ {class_name:20s} → NOT FOUND!")
        
        print("\n" + "=" * 70)
        print("✅ Database Cleanup Completed Successfully!")
        print("=" * 70)
        print("\n💡 Next Steps:")
        print("   1. Restart your API server")
        print("   2. Run test scripts to verify")
        print("   3. Upload new images to test detection\n")
        
    except Exception as e:
        print(f"\n❌ Error during cleanup: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def main():
    """Main function"""
    print("\n⚠️  WARNING: This script will modify your database!")
    print("Make sure you have a backup if needed.\n")
    
    response = input("Continue? (yes/no): ").strip().lower()
    
    if response == "yes":
        cleanup_database()
    else:
        print("\n❌ Cleanup cancelled.")
        print("Run this script with 'yes' when ready.\n")


if __name__ == "__main__":
    main()
