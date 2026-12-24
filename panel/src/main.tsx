import "@fontsource/manrope/600.css";
import "@fontsource/manrope/700.css";
import "@fontsource/instrument-sans/400.css";
import "@fontsource/instrument-sans/600.css";
import "@fontsource/red-hat-mono/400.css";
import "./stil.css";

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { DurumSaglayici } from "./durum";
import { RaporYukleme } from "./ekranlar/RaporYukleme";

function Uygulama() {
  return <RaporYukleme />;
}

createRoot(document.getElementById("kok")!).render(
  <StrictMode>
    <DurumSaglayici>
      <Uygulama />
    </DurumSaglayici>
  </StrictMode>,
);
