import { initializeApp } from "firebase/app";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "AIzaSyAQSlIdqGdzaEqSrmRor44nKSS_PP-WF1o",
  authDomain: "automatizacion-binance.firebaseapp.com",
  projectId: "automatizacion-binance",
  storageBucket: "automatizacion-binance.firebasestorage.app",
  messagingSenderId: "735984755473",
  appId: "1:735984755473:web:26d1a58add145de99722b0",
  measurementId: "G-D0WJJMR29Z"
};

const app = initializeApp(firebaseConfig);
export const db = getFirestore(app);
