

import mesa
import pandas as pd
import random
import numpy as np
from datetime import datetime
from mesa.space import ContinuousSpace
from utils import haversine_distance
from config import DISEASES, MODEL_CONFIG


class SimplePatient(mesa.Agent):
    
    
    def __init__(self, unique_id, model, row_data):
        super().__init__(unique_id, model)
        
        # Compatibility
        self.id = unique_id
        
        # Load data from CSV row
        self.age = int(row_data.get('age', 0))
        self.gender = str(row_data.get('gender', 'U'))
        self.state = str(row_data.get('state', 'Unknown'))
        self.address = str(row_data.get('address', ''))
        
        # Parse symptoms
        symptoms_raw = row_data.get('symptoms', '')
        self.symptoms = []
        if isinstance(symptoms_raw, str) and symptoms_raw and str(symptoms_raw).lower() != 'nan':
            raw_list = [s.strip() for s in symptoms_raw.split(',')]
            self.symptoms = list(set(filter(None, raw_list)))
        
        # Parse date
        date_str = row_data.get('date', '')
        try:
            self.date = datetime.strptime(str(date_str), '%Y-%m-%d')
        except:
            self.date = datetime.now()
        
        # Coordinates
        try:
            self.lat = float(row_data.get('lat', 0.0))
            self.lng = float(row_data.get('lng', 0.0))
        except:
            self.lat = 0.0
            self.lng = 0.0
        
        # Diagnosis state
        self.disease = None
        self.confidence = 0.0
        self.cluster_id = -1
    
    def step(self):
        pass


class InfectioTraceModel(mesa.Model):
    
    
    def __init__(self, data_path, detection_params):
        super().__init__()
        
        self.radius_km = detection_params.get('radius', 20)
        self.days_window = detection_params.get('days', 14)
        self.min_cluster = detection_params.get('min_size', 5)
        
        self.space = ContinuousSpace(x_max=180, y_max=90, torus=False)
        
        # Simple list for agents
        self.agents_list = []
        self.outbreaks = []
        self.running = True
        
        self.load_data(data_path)
    
    def load_data(self, data_path):
        """Load patient data from CSV"""
        try:
            df = pd.read_csv(data_path)
            for idx, row in df.iterrows():
                agent = SimplePatient(idx, self, row)
                self.agents_list.append(agent)
                self.space.place_agent(agent, (agent.lng, agent.lat))
        except Exception as e:
            print(f"Error loading data: {e}")
            raise
    
    def diagnose_patients(self):
        
        diagnosed_count = 0
        
        for agent in self.agents_list:
            if not agent.symptoms:
                agent.disease = "Healthy"
                continue
            
            symptom_set = set(agent.symptoms)
            best_match = None
            best_score = 0.0
            
            for disease_name, disease_info in DISEASES.items():
                disease_symptoms = set(disease_info["symptoms"])
                
                if len(disease_symptoms) == 0:
                    continue
                
                # Calculate match score
                matching_symptoms = symptom_set.intersection(disease_symptoms)
                score = len(matching_symptoms) / len(disease_symptoms)
                
                # Penalty for extra symptoms
                extra_symptoms = symptom_set - disease_symptoms
                penalty = len(extra_symptoms) * 0.1
                score = max(0, score - penalty)
                
                if score > best_score:
                    best_score = score
                    best_match = disease_name
            
            # Assign diagnosis
            if best_score >= MODEL_CONFIG["confidence_threshold"]:
                agent.disease = best_match
                agent.confidence = best_score
                diagnosed_count += 1
            else:
                agent.disease = "Unknown"
                agent.confidence = best_score
        
        return diagnosed_count
    
    def detect_clusters(self):
        
        from sklearn.cluster import DBSCAN
        
        # Get diagnosed patients
        diagnosed = [a for a in self.agents_list if a.disease and a.disease not in ["Unknown", "Healthy"]]
        
        if len(diagnosed) < self.min_cluster:
            return []
        
        # Group by disease
        disease_groups = {}
        for agent in diagnosed:
            if agent.disease not in disease_groups:
                disease_groups[agent.disease] = []
            disease_groups[agent.disease].append(agent)
        
        clusters = []
        cluster_id = 0
        
        for disease, disease_agents in disease_groups.items():
            if len(disease_agents) < self.min_cluster:
                continue
            
            # Create distance matrix using Haversine
            n = len(disease_agents)
            distance_matrix = np.zeros((n, n))
            
            for i in range(n):
                for j in range(i + 1, n):
                    dist = haversine_distance(
                        disease_agents[i].lat, disease_agents[i].lng,
                        disease_agents[j].lat, disease_agents[j].lng
                    )
                    distance_matrix[i][j] = dist
                    distance_matrix[j][i] = dist
            
            
            clustering = DBSCAN(
                eps=self.radius_km,
                min_samples=self.min_cluster,
                metric='precomputed'
            ).fit(distance_matrix)
            
            # Process clusters
            for label in set(clustering.labels_):
                if label == -1:  
                    continue
                
                cluster_agents = [disease_agents[i] for i, l in enumerate(clustering.labels_) if l == label]
                
                if len(cluster_agents) >= self.min_cluster:
                    
                    center_lat = np.mean([a.lat for a in cluster_agents])
                    center_lng = np.mean([a.lng for a in cluster_agents])
                    
                    
                    max_dist = 0
                    for agent in cluster_agents:
                        dist = haversine_distance(center_lat, center_lng, agent.lat, agent.lng)
                        max_dist = max(max_dist, dist)
                    
                    
                    for agent in cluster_agents:
                        agent.cluster_id = cluster_id
                    
                   
                    dates = [a.date for a in cluster_agents if a.date]
                    date_range = (
                        min(dates).strftime('%Y-%m-%d') if dates else 'N/A',
                        max(dates).strftime('%Y-%m-%d') if dates else 'N/A'
                    )
                    
                    
                    states = ', '.join(list(set(a.state for a in cluster_agents))[:3])
                    
                    clusters.append({
                        'cluster_id': cluster_id,
                        'disease': disease,
                        'size': len(cluster_agents),
                        'center_lat': center_lat,
                        'center_lng': center_lng,
                        'radius_km': round(max_dist, 2),
                        'states': states,
                        'date_range': date_range,
                        'ids': [a.id for a in cluster_agents]
                    })
                    
                    cluster_id += 1
        
        return clusters
    
    def step(self):
        random.shuffle(self.agents_list)
        
        self.diagnose_patients()
        
        
        self.outbreaks = self.detect_clusters()
