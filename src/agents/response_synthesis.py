from ..database.pgml_client import PGMLClient
import time

class ResponseSynthesisAgent:
    def __init__(self):
        self.pgml_client = PGMLClient()
    
    def generate_response(self, query, context):
        """Generate response with timing information"""
        start_time = time.time()
        prompt = f"""You are a scientific research assistant specializing in nuclear materials and environmental management at the Savannah River Site (SRS), a key facility in the U.S. Department of Energy complex that has been operational since the 1950s.
        
        Context information:
        {context}
        
        User Query: {query}
        
        Please provide a detailed response that:
        1. Directly addresses the query using only information from the provided context
        2. Maintains scientific accuracy, including specific measurements, dates, and technical data
        3. References specific SRS facilities, operations, or documents mentioned in the context
        4. Acknowledges any limitations in the available information
        5. Uses technical language appropriate for DOE facility documentation
        6. Distinguishes between historical operations and current activities at SRS
        
        Response:"""
        
        response = self.pgml_client.generate_text(prompt)
        processing_time = time.time() - start_time
        
        return response