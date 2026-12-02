# generics CURD
# permission who is allowed for the endpoint
# status = HTTP status like 404 errors etc.
# Response - how we send data to the app / converts into JSON by Django itself
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer, tokens_for, MemberProfileSerializer
from .models import MemberProfile
from .permissions import IsMember

# New User Registration
class RegisterView(generics.CreateAPIView): # generics Create... for creating new objects and POST req.
    serializer_class = RegisterSerializer # checks email, pass etc.
    permission_classes = [permissions.AllowAny] # means anyone can access this endpoint
    authentication_classes = [] # doesn't check for valid login session or token

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data = request.data) # takes info from app, creates instance and passes the info
        serializer.is_valid(raise_exception = True)
        user = serializer.save()
        return Response(
            # tokens_for generates two JWT tokens for new users
            # UserSeriazlier - returns data of the newly created user
            {**tokens_for(user), "user": UserSerializer(user).data},
            status = status.HTTP_201_CREATED,
        )

class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer

class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def delete(self, request):  # delete account
        if not request.user.check_password(request.data.get("password", "")):
            return Response({"password": ["Incorrect password"]}, status=status.HTTP_400_BAD_REQUEST)
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class MemberProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = MemberProfileSerializer
    permission_classes = [IsMember]
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        profile, _ = MemberProfile.objects.get_or_create(user = self.request.user)
        return profile