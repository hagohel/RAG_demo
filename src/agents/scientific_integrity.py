from ..database.pgml_client import PGMLClient
import time

class ScientificIntegrityAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def verify_response(self, response, context):
        """Verify response with timing information"""
        start_time = time.time()
        prompt = f"""As a scientific reviewer specializing in DOE facilities and the Savannah River Site operations, verify the following response:
        
        Response: {response}
        Context: {context}
        
        Please evaluate the response for:
        1. Technical accuracy regarding SRS operations, facilities, and materials
        2. Correct representation of historical vs current activities
        3. Proper use of nuclear terminology and DOE-specific terminology
        4. Accuracy of any measurements, dates, or technical specifications
        5. Consistency with provided context and SRS documentation standards
        
        Provide specific feedback on any inaccuracies or needed improvements."""
        
        verification = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return verification