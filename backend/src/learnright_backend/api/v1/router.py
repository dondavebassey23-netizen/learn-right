from fastapi import APIRouter

from learnright_backend.api.v1 import auth, students, learning, progress, whatsapp, diagnostic, topics, reviews, assessments

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(students.router, prefix="/students", tags=["Students"])
api_router.include_router(learning.router, prefix="/learning", tags=["Learning"])
api_router.include_router(progress.router, prefix="/progress", tags=["Progress"])
api_router.include_router(whatsapp.router, prefix="/whatsapp", tags=["WhatsApp"])
api_router.include_router(diagnostic.router, prefix="/diagnostic", tags=["Diagnostic"])
api_router.include_router(topics.router, prefix="/topics", tags=["Topics"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["AI Reviews"])
api_router.include_router(assessments.router, prefix="/assessments", tags=["Assessments"])