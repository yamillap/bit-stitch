import { BrowserRouter, Route, Routes } from "react-router-dom";
import FlickeringGrid from "./components/FlickeringGrid";
import Navbar from "./components/Navbar";
import Create from "./pages/Create";
import Home from "./pages/Home";

function App() {
  return (
    <>
      <FlickeringGrid maxOpacity={0.6} colors={["#e07aa0", "#6fb487"]} />
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/create" element={<Create />} />
        </Routes>
      </BrowserRouter>
    </>
  );
}

export default App;