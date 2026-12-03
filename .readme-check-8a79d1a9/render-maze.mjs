import fs from 'node:fs/promises';
import { ArcadeRenderer } from './maze-generator.mjs';
const weeks = JSON.parse(await fs.readFile(new URL('calendar.json',import.meta.url), 'utf8'));
// Use GitHub's published day counts and intensity levels, in the calendar schema expected by the renderer.
globalThis.fetch = async (url, request) => {
  if (String(url) !== 'https://api.github.com/graphql' || JSON.parse(request.body).variables.login !== 'Ebadi1382') throw Error('Unexpected request');
  return Response.json({data:{user:{contributionsCollection:{contributionCalendar:{weeks}}}}});
};
for(const [theme,file] of [['github','maze-light.svg'],['github-dark','maze-dark.svg']]) {
  let svg;
  const renderer = new ArcadeRenderer({game:'pacman',platform:'github',username:'Ebadi1382',gameTheme:theme,githubSettings:{accessToken:'local-calendar-adapter'},svgCallback:s=>{svg=s;}});
  await renderer.start();
  if(!svg || !/<(?:animate|style)/.test(svg)) throw Error('Generator returned no animation');
  await fs.writeFile(new URL(file,import.meta.url), svg);
  console.log(file, Buffer.byteLength(svg), 'bytes');
}
