import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import DashboardPage from "./pages/DashboardPage";
import CreateFighterPage from "./pages/CreateFighterPage";
import FighterDetailPage from "./pages/FighterDetailPage";
import ChallengePage from "./pages/ChallengePage";
import BattleViewPage from "./pages/BattleViewPage";
import FighterDiscoveryPage from "./pages/FighterDiscoveryPage";
import FighterProfilePage from "./pages/FighterProfilePage";
import LeaderboardPage from "./pages/LeaderboardPage";
import RatingHistoryPage from "./pages/RatingHistoryPage";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" replace />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/fighters/new" element={<CreateFighterPage />} />
        <Route path="/fighters/:id" element={<FighterDetailPage />} />
        <Route path="/challenge" element={<ChallengePage />} />
        <Route path="/discover" element={<FighterDiscoveryPage />} />
        <Route path="/fighters/public/:id" element={<FighterProfilePage />} />
        <Route path="/fighters/:id/rating" element={<RatingHistoryPage />} />
        <Route path="/leaderboard" element={<LeaderboardPage />} />
        <Route path="/battles/:id" element={<BattleViewPage />} />
      </Routes>
    </BrowserRouter>
  );
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
