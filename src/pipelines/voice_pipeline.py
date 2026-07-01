from resemblyzer import preprocess_wav, VoiceEncoder
import numpy as np 
import io 
import librosa
import streamlit as st

@st.cache_resource
def load_voice_encoder():
    """
    Loads and caches the Resemblyzer VoiceEncoder model used to generate
    speaker-discriminative voice embeddings (d-vectors).
    """
    return VoiceEncoder()

def get_voice_embedding(audio_bytes):
    """
    Converts raw audio bytes into a normalized speaker embedding vector.
    Loads audio using librosa at 16kHz, preprocesses the waveform, 
    and returns the embedding array as a list.
    """
    try:
        encoder = load_voice_encoder()

        # Load raw audio bytes at 16kHz sample rate (Resemblyzer standard)
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        # Preprocess and normalize wav array structure
        wav = preprocess_wav(audio)
        # Generate 256-dimensional speaker embedding vector
        embedding = encoder.embed_utterance(wav)
        return embedding.tolist()

    except Exception as e:
        st.error(f"Error extracting voice embedding {e}")
        return None 

def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    """
    Compares a query voice embedding against a dictionary of student voice embeddings 
    using cosine similarity (dot product of L2-normalized embedding vectors).
    Returns the student ID and score of the best match above the threshold.
    """
    if new_embedding is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    # Calculate cosine similarity against all candidate students
    for sid, stored_embedding in candidates_dict.items():
        if stored_embedding:
            # Resemblyzer embeddings are already L2 normalized, so dot product = cosine similarity
            similarity = np.dot(np.array(new_embedding), np.array(stored_embedding))

            if similarity > best_score:
                best_score = similarity
                best_sid = sid

    # Verify best similarity score matches or exceeds configuration threshold
    if best_score >= threshold:
        return best_sid, best_score
    
    return None, 0.0 
    
def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):
    """
    Splits a bulk classroom audio recording into active speech segments,
    extracts speaker embeddings for each segment, matches identities, 
    and returns a dictionary of student IDs mapped to their max match scores.
    """
    try:
        encoder = load_voice_encoder()

        # Load recording at standard 16kHz sample rate
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        # Detect active speech segments by splitting at silence threshold
        segments = librosa.effects.split(audio, top_db=30)
        
        identified_results = {}

        # Loop through each individual spoken utterance segment
        for start, end in segments:
            # Filter out segments shorter than 0.5 seconds (likely transient noise)
            if (end - start) < sr * 0.5:
                continue 
            
            # Slice audio, preprocess, and embed voice segment
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding = encoder.embed_utterance(wav)
            
            # Match segment speaker embedding with student templates
            sid, score = identify_speaker(embedding, candidates_dict, threshold)
            
            if sid:
                # Store match score, capturing the maximum confidence score per student
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score

        return identified_results
    except Exception as e:
        st.error("Bulk Process Error")
        return {}

        


        

            

    
    