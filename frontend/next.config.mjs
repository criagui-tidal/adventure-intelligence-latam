const port = process.env.OFFLINE_DIRECT === '1' ? 5056 : 5055
export default {
  async rewrites() {
    return [{ source: '/api/:path*', destination: 'http://127.0.0.1:' + port + '/api/:path*' }]
  }
}
