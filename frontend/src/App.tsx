import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import PollGenerationPage from './pages/PollGenerationPage';
import Layout from './components/layout/Layout';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/poll" />} />
          <Route path="poll" element={<PollGenerationPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
