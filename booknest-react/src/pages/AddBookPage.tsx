import { Navigate } from "react-router-dom";
export default function AddBookPage() {
  return <Navigate to="/library?new=1" replace />;
}
