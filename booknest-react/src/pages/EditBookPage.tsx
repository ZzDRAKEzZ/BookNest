import { Navigate, useParams } from "react-router-dom";
export default function EditBookPage() {
  const { bookId } = useParams();
  return (
    <Navigate
      to={"/library?edit=" + encodeURIComponent(bookId ?? "")}
      replace
    />
  );
}
