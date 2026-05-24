from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer('all-MiniLM-L6-v2')

def match_resume(resume_text, job_desc):

    resume_text = resume_text.lower()
    job_desc = job_desc.lower()

    emb = model.encode([resume_text, job_desc])

    score = util.cos_sim(emb[0], emb[1]).item()

    return round(score * 100, 2)