import './globals.css'

export const metadata = {
  title: 'LemonBot Dashboard',
  description: 'Monitor and control LemonBot',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
