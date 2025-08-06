from ..database.pgml_client import PGMLClient
import time

class ReviewRefinementAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def refine_response(self, response, verification):
        """Refine response with timing information"""
        start_time = time.time()
        prompt = f"""As a technical editor specializing in Savannah River Site documentation, refine the following response based on the verification feedback:

        Original Response: {response}
        Verification Feedback: {verification}
        
        Please provide an improved version that:
        1. Addresses any identified technical inaccuracies about SRS operations
        2. Maintains consistency with DOE and SRS documentation standards
        3. Clearly distinguishes between historical and current site activities
        4. Uses precise terminology for nuclear materials, facilities, and processes
        5. Preserves relevant technical data while improving clarity
        6. Reflects the current operational structure under Savannah River Nuclear Solutions (SRNS) and Savannah River Remediation (SRR)
        
        Refined Response:"""
        
        refined_response = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return refined_response