from typing import Dict, Optional, Set, Any
from sentence_transformers import SentenceTransformer, util
from .base import BaseAnalysis

# -------------------------------
# CONFIG
# -------------------------------
HIGH_PRIORITY_LIMIT = 5
SEMANTIC_THRESHOLD = 0.75

# STOPWORDS = {
#     "candidate", "experience", "familiarity", "skills", "management",
#     "performance", "control", "applications", "developer", "practices",
#     "maintain", "integration", "scalable", "reliability", "like", "string"
# }


STOPWORDS = {
    # generic resume words
    "candidate","experience","experiences","professional","role","roles",
    "responsible","responsibility","responsibilities","worked","working",
    "team","teams","member","members","environment","environments",
    "ability","abilities","strong","excellent","good","best",
    "knowledge","understanding","hands","hands-on","expertise",
    "familiarity","skills","skillset","competency","competencies",
    "management","manage","managing","manager","lead","leader","leadership",
    "performance","perform","performing","improve","improvement",
    "optimize","optimization","quality","efficient","effectively",
    "control","support","supported","supporting",
    "maintain","maintenance","maintaining","integration","integrated",
    "scalable","scalability","reliable","reliability",

    # tech fluff
    "application","applications","system","systems","software","solution",
    "solutions","platform","platforms","service","services","tool","tools",
    "framework","frameworks","library","libraries","api","apis",
    "database","databases","server","servers","client","clients",
    "frontend","backend","fullstack","cloud","network","networks",
    "deployment","deploy","deployed","development","design","designed",
    "testing","tested","debugging","debugged","monitoring",

    # action verbs (resume noise)
    "develop","developed","developing","build","built","building",
    "create","created","creating","implement","implemented",
    "execute","executed","executing","deliver","delivered",
    "analyze","analyzed","analysis","evaluate","evaluated",
    "collaborate","collaborated","coordinate","coordinated",

    # soft skills
    "communication","communicate","communicated",
    "problem","problems","problem-solving",
    "critical","thinking","adaptable","flexible",
    "motivated","self","fast","paced",

    # filler words
    "like","such","various","multiple","including","etc",
    "based","using","used","use","within","across",
    "ensure","ensured","ensuring","assist","assisted",
    "high","low","end","end-to-end",

    # programming noise
    "code","coding","program","programming",
    "function","functions","method","methods",
    "class","classes","object","objects",
    "string","data","file","files","input","output"
}




# TECH_WHITELIST = {
#     "python", "django", "rest", "api", "backend", "databases",
#     "mysql", "postgresql", "sql", "mongodb", "redis",
#     "cloud", "docker", "kubernetes", "aws", "gcp", "azure",
#     "ci/cd", "github", "gitlab", "linux", "flask", "fastapi",
#     "react", "node", "devops", "microservices"
# }







TECH_WHITELIST = {
    # languages
    "python","java","javascript","typescript","c","c++","c#","go","rust","php",
    "ruby","kotlin","swift","bash","shell",

    # backend & frameworks
    "django","django-rest","drf","flask","fastapi","spring","springboot",
    "express","nestjs","node","nodejs","laravel","rails",

    # frontend
    "react","reactjs","next","nextjs","vue","angular","html","css","tailwind",
    "bootstrap","sass",

    # apis & protocols
    "api","apis","rest","restful","graphql","grpc","websocket","http","https",
    "json","xml",

    # databases
    "sql","mysql","postgresql","postgres","sqlite","oracle",
    "mongodb","redis","cassandra","dynamodb","elasticsearch","neo4j",

    # cloud & devops
    "aws","gcp","azure","cloud","docker","kubernetes","k8s",
    "terraform","ansible","jenkins","github-actions","ci","cd","ci/cd",
    "nginx","apache",

    # version control
    "git","github","gitlab","bitbucket",

    # os & infra
    "linux","unix","windows","ubuntu","centos",

    # architecture & patterns
    "backend","frontend","fullstack","microservices","monolith",
    "mvc","mvt","soa","event-driven",

    # data & ai (safe to include)
    "pandas","numpy","scikit-learn","tensorflow","pytorch",
    "machine-learning","deep-learning","nlp",

    # testing & tooling
    "pytest","unittest","jest","selenium","postman","swagger","openapi",

    # messaging & queues
    "rabbitmq","kafka","sqs","pubsub",

    # security
    "jwt","oauth","oauth2","sso","ssl","tls","encryption"
}




# NORMALIZATION_MAP = {
#     "react.js": "react",
#     "next.js": "react",
#     "restful": "rest",
#     "apis": "api",
#     "database": "databases",
#     "db": "databases",
#     "ci-cd": "ci/cd",
#     "cicd": "ci/cd",
#}



NORMALIZATION_MAP = {
    # React / Frontend
    "react.js": "react",
    "reactjs": "react",
    "next.js": "react",
    "nextjs": "react",
    "vue.js": "vue",
    "vuejs": "vue",
    "angular.js": "angular",
    "angularjs": "angular",

    # Backend frameworks
    "django-rest": "django",
    "django-rest-framework": "django",
    "drf": "django",
    "spring-boot": "springboot",
    "spring boot": "springboot",
    "node.js": "node",
    "nodejs": "node",

    # APIs
    "restful": "rest",
    "rest-api": "api",
    "rest apis": "api",
    "apis": "api",
    "web-apis": "api",

    # Databases
    "database": "databases",
    "databases": "databases",
    "db": "databases",
    "rdbms": "databases",
    "nosql": "mongodb",
    "mongo": "mongodb",
    "mongo-db": "mongodb",
    "postgre": "postgresql",
    "postgres": "postgresql",

    # DevOps / CI-CD
    "ci-cd": "ci/cd",
    "cicd": "ci/cd",
    "continuous-integration": "ci/cd",
    "continuous-delivery": "ci/cd",
    "github-actions": "ci/cd",
    "gitlab-ci": "ci/cd",

    # Cloud
    "amazon-web-services": "aws",
    "google-cloud": "gcp",
    "google-cloud-platform": "gcp",
    "microsoft-azure": "azure",

    # Containers
    "docker-compose": "docker",
    "k8s": "kubernetes",

    # Languages
    "py": "python",
    "js": "javascript",
    "ts": "typescript",

    # Architecture
    "micro-service": "microservices",
    "micro-service-architecture": "microservices",
    "soa": "microservices",

    # OS
    "gnu-linux": "linux",
    "ubuntu-linux": "linux",

    # Misc
    "json-api": "json",
    "http-rest": "http"
}












# -------------------------------
# AI MODEL (loaded once)
# -------------------------------
_embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# -------------------------------
# UTILITIES
# -------------------------------
def normalize_keyword(k: str) -> str:
    k = k.lower().strip()
    return NORMALIZATION_MAP.get(k, k)


def extract_tech_keywords(text: str) -> Set[str]:
    text_lower = text.lower()
    found = set()
    for skill in TECH_WHITELIST:
        if skill in text_lower:
            found.add(skill)
    return found


def semantic_match(
    resume_skills: Set[str],
    jd_skills: Set[str],
    threshold: float = SEMANTIC_THRESHOLD
) -> Set[str]:
    """
    AI semantic skill matching using embeddings
    """
    if not resume_skills or not jd_skills:
        return set()

    resume_list = list(resume_skills)
    jd_list = list(jd_skills)

    resume_vecs = _embedding_model.encode(resume_list, convert_to_tensor=True)
    jd_vecs = _embedding_model.encode(jd_list, convert_to_tensor=True)

    cosine_scores = util.cos_sim(jd_vecs, resume_vecs)

    matched = set()
    for i, jd_skill in enumerate(jd_list):
        if cosine_scores[i].max().item() >= threshold:
            matched.add(jd_skill)

    return matched


# -------------------------------
# ANALYSIS CLASS
# -------------------------------
class KeywordAnalysis(BaseAnalysis):
    async def analyze(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Dict[str, Any]:

        # if not job_description and not industry:
        #     return {
        #         "resume_keywords": [],
        #         "job_description_keywords": [],
        #         "matched_keywords": [],
        #         "missing_keywords": [],
        #         "score": 0
        #     }


        # Resume-only mode
        if not job_description and not industry:
             resume_keywords = {
                 normalize_keyword(k)
                 for k in extract_tech_keywords(resume_text)
             }
         
             return {
                    "mode": "resume_only",
                    "resume_keywords": sorted(resume_keywords),
                    "job_description_keywords": [],
                    "matched_keywords": sorted(resume_keywords),  # 👈 KEY FIX
                    "missing_keywords": [],
                    "score": 100 if resume_keywords else 0  # 👈 numeric score
                 }
     

        reference_text = " ".join(part for part in [job_description, industry] if part)

        # 1️⃣ Extract keywords (rule-based)
        resume_keywords = {
            normalize_keyword(k)
            for k in extract_tech_keywords(resume_text)
        }

        job_keywords = {
            normalize_keyword(k)
            for k in extract_tech_keywords(reference_text)
        }

        # 2️⃣ Exact ATS matches
        exact_matched = resume_keywords & job_keywords

        # 3️⃣ AI semantic matches (NEW)
        ai_matched = semantic_match(
            resume_keywords - exact_matched,
            job_keywords - exact_matched
        )

        # 4️⃣ Final matched & missing
        matched = exact_matched | ai_matched
        missing = job_keywords - matched

        # 5️⃣ Score (ATS-realistic)
        score = round(
            (len(matched) / len(job_keywords)) * 100, 2
        ) if job_keywords else 0

        return {
            "resume_keywords": sorted(resume_keywords),
            "job_description_keywords": sorted(job_keywords),
            "matched_keywords": sorted(matched),
            "missing_keywords": sorted(missing)[:HIGH_PRIORITY_LIMIT],
            "score": score
        }


