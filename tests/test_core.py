import unittest
from app.services.preprocessing import preprocess_text
from app.services.chunking import chunk_text

class TestCoreServices(unittest.TestCase):
    def test_preprocessing(self):
        raw_text = "   This  is   a \n\ntest\ntext with   extra spaces.   "
        expected = "This is a test text with extra spaces."
        self.assertEqual(preprocess_text(raw_text), expected)
        
    def test_chunking(self):
        # Create a text with 100 words
        text = " ".join([f"word{i}" for i in range(100)])
        
        # Chunk with size 60, overlap 20
        # Expected: 
        # C1: 0-59 (60 words)
        # C2: 40-99 (60 words) -> total 2 chunks
        chunks = chunk_text(text, chunk_size=60, overlap=20)
        
        self.assertEqual(len(chunks), 2)
        self.assertEqual(len(chunks[0].split()), 60)
        self.assertEqual(chunks[0].split()[0], "word0")
        self.assertEqual(chunks[1].split()[0], "word40")

if __name__ == '__main__':
    unittest.main()
