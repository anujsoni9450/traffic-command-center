import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json

class MitigationRAG:
    """
    RAG-based mitigation strategy recommender.
    Uses TF-IDF similarity to find historical playbooks matching the event scenario.
    """
    def __init__(self):
        # Bangalore specific playbooks
        self.playbooks = [
            {
                "event_type": "Political Rally",
                "title": "National Leader Rally at Palace Grounds",
                "scenario_description": "Massive political gathering with 100,000+ attendees. VVIP movement along Airport Road to Palace Grounds.",
                "recommended_actions": [
                    "Deploy traffic marshals 2km radius around venue.",
                    "Halt heavy vehicles on connecting arterial roads 3 hours prior.",
                    "Establish dedicated VVIP corridor.",
                    "Use variable message signs (VMS) on ORR to divert airport traffic.",
                    "Coordinate with BMTC for special shuttle services."
                ],
                "barricade_pattern": "Triple-layer barricading at main gates. Funnel barricades for crowd control.",
                "diversion_strategy": "Divert regular traffic via Sankey Road and Jayamahal Road.",
                "manpower_allocation": "1 inspector, 4 sub-inspectors, 50 constables per sector.",
                "communication_protocol": "Dedicated VHF channel for event. Hourly updates to local radio stations.",
                "estimated_setup_time": "12 hours",
                "risk_factors": ["VVIP Security", "Stampede risk at entry", "Airport traffic disruption"],
                "success_tips": "Early communication to tech parks on ORR to stagger exit times."
            },
            {
                "event_type": "Cricket Match",
                "title": "IPL Match at Chinnaswamy Stadium",
                "scenario_description": "T20 cricket match with 40,000 capacity crowd. High pedestrian movement around MG Road and Cubbon Park.",
                "recommended_actions": [
                    "Restrict parking on Queens Road and MG Road.",
                    "Pedestrianize surrounding streets 2 hours before match.",
                    "Coordinate with Namma Metro for extended timings and increased frequency.",
                    "Deploy towing vehicles at 5 key intersections to clear unauthorized parking."
                ],
                "barricade_pattern": "Pedestrian walkways separated by rope and steel barricades.",
                "diversion_strategy": "Divert traffic coming from Shivajinagar towards Ulsoor.",
                "manpower_allocation": "2 inspectors, 8 sub-inspectors, 80 constables.",
                "communication_protocol": "Social media updates for parking availability.",
                "estimated_setup_time": "6 hours",
                "risk_factors": ["Pedestrian-vehicle conflict", "Illegal parking blocking traffic"],
                "success_tips": "Encourage metro usage by offering bundled match+metro tickets."
            },
            {
                "event_type": "Religious Festival",
                "title": "Ganesh Chaturthi Immersion at Sankey Tank",
                "scenario_description": "Large processions moving slowly through narrow streets towards immersion points.",
                "recommended_actions": [
                    "Map out approved procession routes and publish in advance.",
                    "Remove low-hanging cables along the routes.",
                    "Create one-way loops around immersion lakes.",
                    "Deploy temporary watchtowers at major junctions."
                ],
                "barricade_pattern": "Staggered barricades to control procession speed.",
                "diversion_strategy": "Block all heavy vehicles entering city limits. Divert cars away from procession routes.",
                "manpower_allocation": "Maximum deployment. Sector-wise duty shifts.",
                "communication_protocol": "WhatsApp groups with local organizers.",
                "estimated_setup_time": "24 hours",
                "risk_factors": ["Crowd surge", "Noise pollution", "Slow movement causing gridlock"],
                "success_tips": "Implement a staggered slot system for different localities to immerse idols."
            },
            {
                "event_type": "Construction",
                "title": "Metro Construction on ORR (Silk Board to KR Puram)",
                "scenario_description": "Long-term lane closures on major IT corridor due to pier construction.",
                "recommended_actions": [
                    "Strict enforcement of bus lanes to ensure public transport efficiency.",
                    "Pothole filling on alternate routes (service roads).",
                    "Deploy marshals at U-turns to prevent bottlenecks.",
                    "Staggered work timings for adjacent tech parks."
                ],
                "barricade_pattern": "Continuous concrete jersey barriers with reflective tapes.",
                "diversion_strategy": "Suggest alternate routes via Sarjapur Road or old HAL road.",
                "manpower_allocation": "Continuous deployment of traffic wardens funded by contractors.",
                "communication_protocol": "Weekly advisories on lane shifts.",
                "estimated_setup_time": "Long-term (Ongoing)",
                "risk_factors": ["Accidents due to unlit barricades", "Waterlogging during rains"],
                "success_tips": "Ensure minimum 2 motorable lanes are available at all times."
            },
            {
                "event_type": "Protest",
                "title": "Bandh/Protest at Freedom Park",
                "scenario_description": "Sudden gathering of protesters blocking major roads near Majestic and Anand Rao Circle.",
                "recommended_actions": [
                    "Contain gathering within Freedom Park limits.",
                    "Divert KSRTC/BMTC buses entering Majestic bus stand to alternate gates.",
                    "Deploy anti-riot vehicles as a preventive measure.",
                    "Continuous drone surveillance."
                ],
                "barricade_pattern": "Heavy rapid-deployment barricades to block procession towards Vidhana Soudha.",
                "diversion_strategy": "Divert traffic away from Seshadri Road.",
                "manpower_allocation": "High mobilization of reserve police.",
                "communication_protocol": "Direct link with law and order police.",
                "estimated_setup_time": "1-2 hours (Rapid Response)",
                "risk_factors": ["Violence", "Unplanned road blocks"],
                "success_tips": "Maintain continuous dialogue with protest leaders to keep them within designated areas."
            }
        ]
        
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.corpus = [pb["scenario_description"] + " " + " ".join(pb["recommended_actions"]) for pb in self.playbooks]
        self.tfidf_matrix = self.vectorizer.fit_transform(self.corpus)

    def search(self, query: str, top_k: int = 1) -> list:
        """Search playbooks using TF-IDF and Cosine Similarity"""
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0.05: # Minimum threshold
                result = self.playbooks[idx].copy()
                result["similarity_score"] = float(similarities[idx])
                results.append(result)
        
        return results

    def get_advisory(self, event_type: str, zone: str, crowd_size: int, severity: int) -> dict:
        """Build context-aware advisory combining playbook + specific recommendations"""
        
        # 1. Base query on event details
        query = f"{event_type} gathering of {crowd_size} people in {zone} causing severity {severity} congestion."
        
        # 2. Retrieve playbooks
        matched_playbooks = self.search(query)
        
        # 3. If no match, try filtering by event type directly or use a fallback
        if not matched_playbooks:
            exact_match = [pb for pb in self.playbooks if pb["event_type"].lower() == event_type.lower()]
            if exact_match:
                matched_playbooks = [exact_match[0]]
            else:
                return self._get_fallback_advisory(event_type, zone)
                
        best_playbook = matched_playbooks[0]
        
        # 4. Dynamically adjust based on severity and crowd
        advisory = {
            "source_playbook": best_playbook["title"],
            "recommended_actions": best_playbook["recommended_actions"].copy(),
            "barricade_pattern": best_playbook["barricade_pattern"],
            "diversion_strategy": best_playbook["diversion_strategy"],
            "manpower_allocation": best_playbook["manpower_allocation"],
            "communication_protocol": best_playbook["communication_protocol"],
            "estimated_setup_time": best_playbook["estimated_setup_time"]
        }
        
        if severity >= 4:
            advisory["recommended_actions"].insert(0, f"URGENT: Issue Level {severity} traffic advisory for {zone} immediately.")
            advisory["manpower_allocation"] += " (Request 50% reserve reinforcements due to high severity)."
            
        if crowd_size > 50000:
             advisory["recommended_actions"].append("Coordinate with ambulance services for standby at 4 key peripheral locations.")
             
        return advisory
        
    def _get_fallback_advisory(self, event_type: str, zone: str) -> dict:
        return {
            "source_playbook": "General Event Protocol",
            "recommended_actions": [
                f"Deploy standard traffic management protocol for {event_type}.",
                f"Monitor key intersections in {zone} via CCTV.",
                "Ensure emergency vehicle corridors remain clear."
            ],
            "barricade_pattern": "Standard perimeter barricading.",
            "diversion_strategy": "Local diversions based on real-time pile-up.",
            "manpower_allocation": "Standard local station deployment.",
            "communication_protocol": "Standard wireless updates.",
            "estimated_setup_time": "2 hours"
        }

if __name__ == '__main__':
    rag = MitigationRAG()
    adv = rag.get_advisory("Political Rally", "Madiwala", 120000, 5)
    print(json.dumps(adv, indent=2))
