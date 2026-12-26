// Configuração pública do Firebase (não é senha; quem protege os dados são as regras do Firestore).
window.BERGAMOTA_FIREBASE = {
  apiKey: "AIzaSyA6TeToA_0zMmCt8tXxkT8Sz-fhsdYWj30",
  authDomain: "bergamota-57b26.firebaseapp.com",
  projectId: "bergamota-57b26",
  storageBucket: "bergamota-57b26.firebasestorage.app",
  messagingSenderId: "810827898467",
  appId: "1:810827898467:web:6226c8f97b14c7203a6256"
};
// Contas Google que podem entrar. Precisa bater com firestore.rules.
window.BERGAMOTA_EMAILS = [
  "melofvitor@gmail.com",
  "hjsvieira5@gmail.com"
];
// Login por redirecionamento pelo próprio domínio (só para quando a janela do Google não abre, como no app instalado).
// Ligue (true) somente depois de cadastrar https://bergamota-xi.vercel.app/__/auth/handler no cliente OAuth do Google Cloud.
window.BERGAMOTA_AUTH_PROXY = false;
