'''
InfectioTrace Data Generator
Generates synthetic patient data for testing
'''

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional
from config import DISEASES, ALL_SYMPTOMS, INDIAN_STATES, STATE_COORDINATES

class DataGenerator:
    """Generate synthetic patient data for testing"""
    
    @staticmethod
    def generate_patients(n_patients: int = 1000, 
                         disease_distribution: Optional[Dict[str, float]] = None,
                         create_clusters: bool = True,
                         n_clusters: int = 3) -> pd.DataFrame:
        """
        Generate synthetic patient data
        
        Args:
            n_patients: Number of patients to generate
            disease_distribution: Optional distribution of diseases
            create_clusters: Whether to create outbreak clusters
            n_clusters: Number of outbreak clusters to create
            
        Returns:
            DataFrame with patient data
        """
        np.random.seed(42)
        
        # Default disease distribution
        if disease_distribution is None:
            diseases = list(DISEASES.keys())
            disease_distribution = {d: 1.0/len(diseases) for d in diseases}
        
        patients = []
        
        if create_clusters and n_clusters > 0:
            # Create clustered outbreaks
            cluster_size = n_patients // (n_clusters + 1)
            
            for cluster_idx in range(n_clusters):
                # Select disease for cluster
                disease = np.random.choice(
                    list(disease_distribution.keys()),
                    p=list(disease_distribution.values())
                )
                
                # Select a center state
                state = np.random.choice(INDIAN_STATES)
                base_lat, base_lng = STATE_COORDINATES.get(state, (20.5937, 78.9629))
                
                # Generate date range for cluster (within 7 days)
                start_date = datetime.now() - timedelta(days=np.random.randint(5, 20))
                
                # Create cluster patients
                for i in range(cluster_size):
                    # Get symptoms for disease
                    disease_symptoms = DISEASES[disease]["symptoms"].copy()
                    n_symptoms = np.random.randint(max(2, len(disease_symptoms) - 2), len(disease_symptoms) + 1)
                    symptoms = np.random.choice(disease_symptoms, size=min(n_symptoms, len(disease_symptoms)), replace=False).tolist()
                    
                    # Cluster patients close together (within ~10km)
                    lat = base_lat + np.random.normal(0, 0.05)  # ~5km radius
                    lng = base_lng + np.random.normal(0, 0.05)
                    
                    # Dates within cluster time window
                    days_offset = np.random.randint(0, 7)
                    date = start_date + timedelta(days=days_offset)
                    
                    patients.append({
                        "patient_id": len(patients) + 1,
                        "age": np.random.randint(1, 85),
                        "gender": np.random.choice(["M", "F", "Other"]),
                        "symptoms": ",".join(symptoms),
                        "lat": lat,
                        "lng": lng,
                        "date": date.strftime("%Y-%m-%d"),
                        "state": state,
                        "address": f"Address {len(patients)+1}, {state}"
                    })
            
            # Fill remaining with random patients
            remaining = n_patients - len(patients)
        else:
            remaining = n_patients
        
        # Generate remaining random patients
        for i in range(remaining):
            # Select disease based on distribution
            disease = np.random.choice(
                list(disease_distribution.keys()),
                p=list(disease_distribution.values())
            )
            
            # Get symptoms for disease (with some noise)
            disease_symptoms = DISEASES[disease]["symptoms"].copy()
            n_symptoms = np.random.randint(2, min(len(disease_symptoms) + 1, 5))
            symptoms = np.random.choice(disease_symptoms, size=n_symptoms, replace=False).tolist()
            
            # Add random symptoms occasionally
            if np.random.random() < 0.2:
                other_symptoms = [s for s in ALL_SYMPTOMS if s not in symptoms]
                if other_symptoms:
                    symptoms.append(np.random.choice(other_symptoms))
            
            # Select state and coordinates
            state = np.random.choice(INDIAN_STATES)
            base_lat, base_lng = STATE_COORDINATES.get(state, (20.5937, 78.9629))
            
            # Add random offset for variation
            lat = base_lat + np.random.uniform(-1.0, 1.0)
            lng = base_lng + np.random.uniform(-1.0, 1.0)
            
            # Generate date (last 30 days)
            days_ago = np.random.randint(0, 30)
            date = datetime.now() - timedelta(days=days_ago)
            
            patients.append({
                "patient_id": len(patients) + 1,
                "age": np.random.randint(1, 85),
                "gender": np.random.choice(["M", "F", "Other"]),
                "symptoms": ",".join(symptoms),
                "lat": lat,
                "lng": lng,
                "date": date.strftime("%Y-%m-%d"),
                "state": state,
                "address": f"Address {len(patients)+1}, {state}"
            })
        
        return pd.DataFrame(patients)
