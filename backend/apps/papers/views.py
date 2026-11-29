import logging
import re
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.credits.services import InsufficientCreditsError, atomic_consume
from apps.papers.models import PaperDocument
from apps.papers.serializers import AskSerializer, SummarizeSerializer
from apps.papers.engine import extract_and_chunk_pdf, answer_question, summarize_chunks

logger = logging.getLogger(__name__)
MAX_PDF_BYTES = 10 * 1024 * 1024
SAFE_FILENAME = re.compile(r"[^\w.\- ]")


class PaperListView(APIView):
    def get(self, request):
        papers = PaperDocument.objects.filter(user=request.user).values(
            "id", "title", "num_pages", "created_at"
        )
        return Response({"papers": list(papers)})


class PaperUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)
        if not uploaded.name.lower().endswith(".pdf"):
            return Response({"error": "Only PDF files are allowed."}, status=status.HTTP_400_BAD_REQUEST)
        if uploaded.size > MAX_PDF_BYTES:
            return Response({"error": "File exceeds 10 MB limit."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num_pages, chunks = extract_and_chunk_pdf(uploaded.read())
        except Exception:
            logger.exception("PDF parse failed for user %s", request.user.user_id)
            return Response({"error": "Failed to parse PDF."}, status=status.HTTP_400_BAD_REQUEST)

        if not chunks:
            return Response({"error": "No readable text found in PDF."}, status=status.HTTP_400_BAD_REQUEST)

        title = SAFE_FILENAME.sub("", uploaded.name)[:255] or "paper.pdf"
        doc = PaperDocument.objects.create(
            user=request.user,
            title=title,
            num_pages=num_pages,
            chunks=chunks,
        )
        return Response(
            {"id": doc.id, "title": doc.title, "num_pages": doc.num_pages, "chunks": len(chunks)},
            status=status.HTTP_201_CREATED,
        )


class PaperAskView(APIView):
    def post(self, request):
        ser = AskSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid question."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            doc = PaperDocument.objects.get(id=ser.validated_data["paper_id"], user=request.user)
        except PaperDocument.DoesNotExist:
            return Response({"error": "Paper not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            new_balance = atomic_consume(request.user, 1)
        except InsufficientCreditsError as e:
            return Response({"error": str(e)}, status=status.HTTP_402_PAYMENT_REQUIRED)

        try:
            answer, source_hint = answer_question(doc.chunks, ser.validated_data["question"])
            return Response({
                "answer": answer,
                "source_hint": source_hint,
                "balance": new_balance,
            })
        except Exception:
            logger.exception("QA failed for paper %d", doc.id)
            return Response({"error": "QA processing failed."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PaperSummarizeView(APIView):
    def post(self, request):
        ser = SummarizeSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid paper ID."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            doc = PaperDocument.objects.get(id=ser.validated_data["paper_id"], user=request.user)
        except PaperDocument.DoesNotExist:
            return Response({"error": "Paper not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            new_balance = atomic_consume(request.user, 1)
        except InsufficientCreditsError as e:
            return Response({"error": str(e)}, status=status.HTTP_402_PAYMENT_REQUIRED)

        try:
            summary = summarize_chunks(doc.chunks)
            return Response({"summary": summary, "balance": new_balance})
        except Exception:
            logger.exception("Summarize failed for paper %d", doc.id)
            return Response({"error": "Summarization failed."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
