from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.core.files.base import ContentFile
from base64 import b64decode

from .models import UserFace, AccessTerminal, AccessEvent
from .serializers import UserFaceSerializer, AccessTerminalSerializer, AccessEventSerializer
from .face_utils import pseudo_embedding_from_bytes, cosine_similarity

# --- Permiso: Admin o staff para administrar ---
class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)

# --- Autenticación de terminal por api_key (cabecera X-Terminal-Key) ---
def get_terminal_from_request(request):
    key = request.headers.get("X-Terminal-Key")
    if not key:
        return None
    try:
        return AccessTerminal.objects.get(api_key=key, activo=True)
    except AccessTerminal.DoesNotExist:
        return None

class AccessTerminalViewSet(viewsets.ModelViewSet):
    queryset = AccessTerminal.objects.all()
    serializer_class = AccessTerminalSerializer
    permission_classes = [IsAdmin]

class UserFaceViewSet(viewsets.ModelViewSet):
    queryset = UserFace.objects.select_related("usuario")
    serializer_class = UserFaceSerializer
    permission_classes = [permissions.IsAuthenticated]  # puedes afinar (solo admin, etc.)

    @action(detail=False, methods=["post"], url_path="enroll-image")
    def enroll_image(self, request):
        """
        Enrolar a partir de imagen base64. Campos:
        - usuario: id
        - image_b64: 'data:image/jpeg;base64,...' o solo base64
        """
        user_id = request.data.get("usuario")
        img_b64 = request.data.get("image_b64")
        if not user_id or not img_b64:
            return Response({"detail": "usuario y image_b64 son requeridos"}, status=400)

        # limpiar header si viene data:...
        if "," in img_b64:
            img_b64 = img_b64.split(",", 1)[1]
        raw = b64decode(img_b64)
        emb = pseudo_embedding_from_bytes(raw)

        face = UserFace.objects.create(usuario_id=user_id, embedding=emb)
        face.imagen_referencia.save(f"{face.id}.jpg", ContentFile(raw), save=True)

        return Response(UserFaceSerializer(face).data, status=201)

    @action(detail=False, methods=["post"], url_path="enroll-embedding")
    def enroll_embedding(self, request):
        """
        Enrolar a partir de embedding (lista de floats).
        Campos: usuario: id, embedding: [floats...]
        """
        user_id = request.data.get("usuario")
        embedding = request.data.get("embedding")
        if not user_id or not embedding:
            return Response({"detail": "usuario y embedding son requeridos"}, status=400)
        if not isinstance(embedding, list):
            return Response({"detail": "embedding debe ser lista de floats"}, status=400)

        face = UserFace.objects.create(usuario_id=user_id, embedding=embedding)
        return Response(UserFaceSerializer(face).data, status=201)

class AccessEventViewSet(viewsets.ReadOnlyModelViewSet):
    """Listar eventos; el alta se hace en verify/identify."""
    queryset = AccessEvent.objects.select_related("terminal", "usuario")
    serializer_class = AccessEventSerializer
    permission_classes = [IsAdmin]

    @action(detail=False, methods=["post"], url_path="verify", permission_classes=[permissions.AllowAny])
    def verify(self, request):
        """
        Verifica si la imagen/embedding coincide con UN usuario específico (1:1).
        Headers: X-Terminal-Key: <api_key>
        Body:
          - usuario: id
          - image_b64 o embedding
          - threshold (opcional, default 0.75)
        """
        terminal = get_terminal_from_request(request)
        if not terminal:
            return Response({"detail": "Terminal no autorizada"}, status=401)

        user_id = request.data.get("usuario")
        threshold = float(request.data.get("threshold", 0.75))
        embedding = request.data.get("embedding")
        image_b64 = request.data.get("image_b64")
        snapshot = None

        if not user_id:
            return Response({"detail": "usuario requerido"}, status=400)

        if image_b64:
            if "," in image_b64:
                image_b64 = image_b64.split(",", 1)[1]
            raw = b64decode(image_b64)
            query_emb = pseudo_embedding_from_bytes(raw)
            snapshot = ContentFile(raw)
        elif isinstance(embedding, list):
            query_emb = embedding
        else:
            return Response({"detail": "Proporciona image_b64 o embedding"}, status=400)

        # Todas las caras activas del usuario
        faces = UserFace.objects.filter(usuario_id=user_id, activo=True)
        best = 0.0
        for f in faces:
            if not f.embedding: 
                continue
            sim = cosine_similarity(query_emb, f.embedding)
            best = max(best, sim)

        exito = best >= threshold
        ev = AccessEvent.objects.create(
            terminal=terminal,
            usuario_id=user_id if exito else None,
            metodo=AccessEvent.Metodo.VERIFY,
            exito=exito,
            score=best,
            detalle={"threshold": threshold, "faces": faces.count()}
        )
        if snapshot:
            ev.snapshot.save(f"{ev.id}.jpg", snapshot, save=True)

        return Response(AccessEventSerializer(ev).data, status=200)

    @action(detail=False, methods=["post"], url_path="identify", permission_classes=[permissions.AllowAny])
    def identify(self, request):
        """
        Identifica el usuario más parecido (1:N).
        Headers: X-Terminal-Key
        Body:
          - image_b64 o embedding
          - threshold (opcional, default 0.75)
        """
        terminal = get_terminal_from_request(request)
        if not terminal:
            return Response({"detail": "Terminal no autorizada"}, status=401)

        threshold = float(request.data.get("threshold", 0.75))
        embedding = request.data.get("embedding")
        image_b64 = request.data.get("image_b64")
        snapshot = None

        if image_b64:
            if "," in image_b64:
                image_b64 = image_b64.split(",", 1)[1]
            raw = b64decode(image_b64)
            query_emb = pseudo_embedding_from_bytes(raw)
            snapshot = ContentFile(raw)
        elif isinstance(embedding, list):
            query_emb = embedding
        else:
            return Response({"detail": "Proporciona image_b64 o embedding"}, status=400)

        best_sim = 0.0
        best_user = None

        for f in UserFace.objects.filter(activo=True).select_related("usuario"):
            if not f.embedding:
                continue
            sim = cosine_similarity(query_emb, f.embedding)
            if sim > best_sim:
                best_sim = sim
                best_user = f.usuario

        exito = (best_user is not None) and (best_sim >= threshold)
        ev = AccessEvent.objects.create(
            terminal=terminal,
            usuario=best_user if exito else None,
            metodo=AccessEvent.Metodo.IDENT,
            exito=exito,
            score=best_sim,
            detalle={"threshold": threshold}
        )
        if snapshot:
            ev.snapshot.save(f"{ev.id}.jpg", snapshot, save=True)

        data = AccessEventSerializer(ev).data
        return Response(data, status=200)

