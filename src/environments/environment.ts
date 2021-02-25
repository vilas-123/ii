// This file can be replaced during build by using the `fileReplacements` array.
// `ng build ---prod` replaces `environment.ts` with `environment.prod.ts`.
// The list of file replacements can be found in `angular.json`.

export const environment = {
  production: false,
  // ws_url: "https://asmiuat.com" // asmiuat path
  // ws_url: "http://115.110.89.110:8054" // tata production path
  ws_url: "https://tatastaging.lightinfosys.com", // staging path
  // ws_url: "http://192.168.1.186:8054" // shashank path
  // ws_url: "http://192.168.1.147:8054" // vir path 
  // ws_url: "http://localhost:8054"
  api_url: "https://tataresearchstag.lightinfosys.com"
};

/*
 * In development mode, to ignore zone related error stack frames such as
 * `zone.run`, `zoneDelegate.invokeTask` for easier debugging, you can
 * import the following file, but please comment it out in production mode
 * because it will have performance impact when throw error
 */
// import 'zone.js/dist/zone-error';  // Included with Angular CLI.
  
