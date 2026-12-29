export function generateStaticParams() {
  return [{ id: "demo" }];
}

export default function CustomerDetailLayout({ children }: { children: React.ReactNode }) {
  return children;
}
