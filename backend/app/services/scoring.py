from typing import Dict, List, Optional

class CredibilityScorer:
    def __init__(self):
        # Weights from requirements
        self.weights = {
            "image": 0.35,
            "video": 0.40,
            "audio": 0.25
        }
    
    def calculate_score(self, 
                        image_score: float = 0.0, 
                        video_score: float = 0.0, 
                        audio_score: float = 0.0, 
                        metadata_penalty: float = 0.0,
                        media_type: str = "image") -> Dict:
        """
        Computes the final credibility score.
        Score = 100 - WeightedFakeScores - Penalty
        """
        
        # Normalize inputs if necessary (assuming inputs are 0.0 to 1.0 probability of being fake)
        # Requirement says: (Image Fake Score * 0.35) etc. 
        # If media_type is purely image, video score is 0. But the weights sum to 1.0? 
        # The equation: 100 - (Image * 0.35) - (Video * 0.40) - (Audio * 0.25)
        # implies a multimodal input. If single mode, we might need to adjust or just use the formula as given.
        # However, for a single image, Video and Audio scores are 0.
        # But if Image Fake Score is 1.0 (100%), result is 100 - 0.35 = 99.65? No.
        # The formula likely assumes scores are 0-100? Or the weights are meant to be applied to the *detected* mode.
        
        # Interpretation:
        # If Image is Fake (100), Score should be 0.
        # The provided formula seems specific to a layout where all might be present.
        # Let's adjust for single modality if needed, or stick to strict formula.
        # Strict formula: 100 - (fake_prob * 100 * weight).
        
        # Let's assume scores are 0.0 to 1.0. 
        # Weighted penalty = (Score * 100 * Weight).
        
        web_fake_impact = 0.0
        
        if media_type == "image":
            # If only image, we arguably shouldn't penalize for missing video/audio checks, 
            # OR we treat the Image Weight as 1.0? 
            # Let's upscale the weight to 1.0 for single modality to ensure a 100% fake image gives 0 credibility.
            weight = 1.0
            web_fake_impact += (image_score * 100 * weight)
            
        elif media_type == "video":
            # Video usually includes audio.
            # Let's use Video * 0.6 + Audio * 0.4 split, or stick to the user formula if multimodal analysis runs on video.
            # User formula: Video * 0.40, Audio * 0.25. 
            # Scaling checks out if we sum them? 0.4+0.25 = 0.65.
            # We'll normalize weights to sum to 1.0 for the active components.
            
            active_weights = 0.40 + 0.25
            v_w = 0.40 / active_weights
            a_w = 0.25 / active_weights
            
            web_fake_impact += (video_score * 100 * v_w)
            web_fake_impact += (audio_score * 100 * a_w)
            
        elif media_type == "audio":
             weight = 1.0
             web_fake_impact += (audio_score * 100 * weight)
             
        # Metadata Penalty (e.g., 10 points for anomalies)
        web_fake_impact += metadata_penalty
        
        final_score = 100 - web_fake_impact
        final_score = max(0, min(100, final_score))
        
        classification = "Authentic"
        if final_score < 50:
            classification = "Likely Manipulated"
        elif final_score < 80:
            classification = "Suspicious"
            
        return {
            "score": round(final_score, 2),
            "classification": classification,
            "breakdown": {
                "image_impact": image_score,
                "video_impact": video_score,
                "audio_impact": audio_score,
                "metadata_penalty": metadata_penalty
            }
        }

scorer = CredibilityScorer()
