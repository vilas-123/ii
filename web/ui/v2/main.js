(window["webpackJsonp"] = window["webpackJsonp"] || []).push([["main"],{

/***/ "./src/$$_lazy_route_resource lazy recursive":
/*!**********************************************************!*\
  !*** ./src/$$_lazy_route_resource lazy namespace object ***!
  \**********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

function webpackEmptyAsyncContext(req) {
	// Here Promise.resolve().then() is used instead of new Promise() to prevent
	// uncaught exception popping up in devtools
	return Promise.resolve().then(function() {
		var e = new Error('Cannot find module "' + req + '".');
		e.code = 'MODULE_NOT_FOUND';
		throw e;
	});
}
webpackEmptyAsyncContext.keys = function() { return []; };
webpackEmptyAsyncContext.resolve = webpackEmptyAsyncContext;
module.exports = webpackEmptyAsyncContext;
webpackEmptyAsyncContext.id = "./src/$$_lazy_route_resource lazy recursive";

/***/ }),

/***/ "./src/app/app-routing.module.ts":
/*!***************************************!*\
  !*** ./src/app/app-routing.module.ts ***!
  \***************************************/
/*! exports provided: AppRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppRoutingModule", function() { return AppRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};


var routes = [];
var AppRoutingModule = /** @class */ (function () {
    function AppRoutingModule() {
    }
    AppRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"].forRoot(routes)],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"]]
        })
    ], AppRoutingModule);
    return AppRoutingModule;
}());



/***/ }),

/***/ "./src/app/app.component.css":
/*!***********************************!*\
  !*** ./src/app/app.component.css ***!
  \***********************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/app.component.html":
/*!************************************!*\
  !*** ./src/app/app.component.html ***!
  \************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui active dimmer\" *ngIf=\"common.showloader\">\n  <div class=\"ui loader\"></div>\n</div>\n<app-header></app-header>\n<router-outlet></router-outlet>\n"

/***/ }),

/***/ "./src/app/app.component.ts":
/*!**********************************!*\
  !*** ./src/app/app.component.ts ***!
  \**********************************/
/*! exports provided: AppComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppComponent", function() { return AppComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ./shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};


var AppComponent = /** @class */ (function () {
    function AppComponent(common) {
        this.common = common;
        this.title = 'app';
    }
    AppComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-root',
            template: __webpack_require__(/*! ./app.component.html */ "./src/app/app.component.html"),
            styles: [__webpack_require__(/*! ./app.component.css */ "./src/app/app.component.css")]
        }),
        __metadata("design:paramtypes", [_shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__["CommonServiceService"]])
    ], AppComponent);
    return AppComponent;
}());



/***/ }),

/***/ "./src/app/app.module.ts":
/*!*******************************!*\
  !*** ./src/app/app.module.ts ***!
  \*******************************/
/*! exports provided: AppModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppModule", function() { return AppModule; });
/* harmony import */ var _angular_platform_browser__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/platform-browser */ "./node_modules/@angular/platform-browser/fesm5/platform-browser.js");
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _app_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./app.component */ "./src/app/app.component.ts");
/* harmony import */ var _shared_shared_module__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./shared/shared.module */ "./src/app/shared/shared.module.ts");
/* harmony import */ var ng2_semantic_ui__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! ng2-semantic-ui */ "./node_modules/ng2-semantic-ui/dist/public.js");
/* harmony import */ var _app_routing_module__WEBPACK_IMPORTED_MODULE_6__ = __webpack_require__(/*! ./app-routing.module */ "./src/app/app-routing.module.ts");
/* harmony import */ var _home_home_module__WEBPACK_IMPORTED_MODULE_7__ = __webpack_require__(/*! ./home/home.module */ "./src/app/home/home.module.ts");
/* harmony import */ var _company_details_company_details_module__WEBPACK_IMPORTED_MODULE_8__ = __webpack_require__(/*! ./company-details/company-details.module */ "./src/app/company-details/company-details.module.ts");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_9__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var _environments_environment__WEBPACK_IMPORTED_MODULE_10__ = __webpack_require__(/*! ../environments/environment */ "./src/environments/environment.ts");
/* harmony import */ var _yellowspot_ng_truncate__WEBPACK_IMPORTED_MODULE_11__ = __webpack_require__(/*! @yellowspot/ng-truncate */ "./node_modules/@yellowspot/ng-truncate/dist/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};












var config = { url: _environments_environment__WEBPACK_IMPORTED_MODULE_10__["environment"].ws_url, options: { transports: ['websocket'] } };
var AppModule = /** @class */ (function () {
    function AppModule() {
    }
    AppModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_1__["NgModule"])({
            declarations: [
                _app_component__WEBPACK_IMPORTED_MODULE_3__["AppComponent"]
            ],
            imports: [
                _angular_platform_browser__WEBPACK_IMPORTED_MODULE_0__["BrowserModule"],
                _shared_shared_module__WEBPACK_IMPORTED_MODULE_4__["SharedModule"],
                ng2_semantic_ui__WEBPACK_IMPORTED_MODULE_5__["SuiModule"],
                _angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"],
                _app_routing_module__WEBPACK_IMPORTED_MODULE_6__["AppRoutingModule"],
                _home_home_module__WEBPACK_IMPORTED_MODULE_7__["HomeModule"],
                ngx_socket_io__WEBPACK_IMPORTED_MODULE_9__["SocketIoModule"].forRoot(config),
                _company_details_company_details_module__WEBPACK_IMPORTED_MODULE_8__["CompanyDetailsModule"],
                _yellowspot_ng_truncate__WEBPACK_IMPORTED_MODULE_11__["TruncateModule"]
            ],
            providers: [],
            bootstrap: [_app_component__WEBPACK_IMPORTED_MODULE_3__["AppComponent"]]
        })
    ], AppModule);
    return AppModule;
}());



/***/ }),

/***/ "./src/app/company-details/company-details-routing.module.ts":
/*!*******************************************************************!*\
  !*** ./src/app/company-details/company-details-routing.module.ts ***!
  \*******************************************************************/
/*! exports provided: CompanyDetailsRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsRoutingModule", function() { return CompanyDetailsRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _components_companyinfo_companyinfo_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./components/companyinfo/companyinfo.component */ "./src/app/company-details/components/companyinfo/companyinfo.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};




var routes = [
    { path: "company-details/:id", component: _components_companyinfo_companyinfo_component__WEBPACK_IMPORTED_MODULE_3__["CompanyinfoComponent"] }
];
var CompanyDetailsRoutingModule = /** @class */ (function () {
    function CompanyDetailsRoutingModule() {
    }
    CompanyDetailsRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"].forRoot(routes, { useHash: true })
            ],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"]],
            declarations: []
        })
    ], CompanyDetailsRoutingModule);
    return CompanyDetailsRoutingModule;
}());



/***/ }),

/***/ "./src/app/company-details/company-details.module.ts":
/*!***********************************************************!*\
  !*** ./src/app/company-details/company-details.module.ts ***!
  \***********************************************************/
/*! exports provided: CompanyDetailsModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsModule", function() { return CompanyDetailsModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_companyinfo_companyinfo_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/companyinfo/companyinfo.component */ "./src/app/company-details/components/companyinfo/companyinfo.component.ts");
/* harmony import */ var _components_overview_overview_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./components/overview/overview.component */ "./src/app/company-details/components/overview/overview.component.ts");
/* harmony import */ var _components_ict_ict_component__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./components/ict/ict.component */ "./src/app/company-details/components/ict/ict.component.ts");
/* harmony import */ var _company_details_routing_module__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! .//company-details-routing.module */ "./src/app/company-details/company-details-routing.module.ts");
/* harmony import */ var _angular_platform_browser__WEBPACK_IMPORTED_MODULE_6__ = __webpack_require__(/*! @angular/platform-browser */ "./node_modules/@angular/platform-browser/fesm5/platform-browser.js");
/* harmony import */ var _angular_platform_browser_animations__WEBPACK_IMPORTED_MODULE_7__ = __webpack_require__(/*! @angular/platform-browser/animations */ "./node_modules/@angular/platform-browser/fesm5/animations.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};








var CompanyDetailsModule = /** @class */ (function () {
    function CompanyDetailsModule() {
    }
    CompanyDetailsModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _company_details_routing_module__WEBPACK_IMPORTED_MODULE_5__["CompanyDetailsRoutingModule"],
                _angular_platform_browser__WEBPACK_IMPORTED_MODULE_6__["BrowserModule"],
                _angular_platform_browser_animations__WEBPACK_IMPORTED_MODULE_7__["BrowserAnimationsModule"]
            ],
            declarations: [_components_companyinfo_companyinfo_component__WEBPACK_IMPORTED_MODULE_2__["CompanyinfoComponent"], _components_overview_overview_component__WEBPACK_IMPORTED_MODULE_3__["OverviewComponent"], _components_ict_ict_component__WEBPACK_IMPORTED_MODULE_4__["IctComponent"]]
        })
    ], CompanyDetailsModule);
    return CompanyDetailsModule;
}());



/***/ }),

/***/ "./src/app/company-details/components/animations/animations.ts":
/*!*********************************************************************!*\
  !*** ./src/app/company-details/components/animations/animations.ts ***!
  \*********************************************************************/
/*! exports provided: SlideInOutAnimation */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "SlideInOutAnimation", function() { return SlideInOutAnimation; });
/* harmony import */ var _angular_animations__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/animations */ "./node_modules/@angular/animations/fesm5/animations.js");

var SlideInOutAnimation = [
    Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["trigger"])('slideInOut', [
        Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["state"])('in', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
            'max-height': '2000px', 'opacity': '1', 'visibility': 'visible'
        })),
        Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["state"])('out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
            'max-height': '0px', 'opacity': '0', 'visibility': 'hidden'
        })),
        Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["transition"])('in => out', [Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["group"])([
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('400ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'opacity': '0'
                })),
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('600ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'max-height': '0px'
                })),
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('700ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'visibility': 'hidden'
                }))
            ])]),
        Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["transition"])('out => in', [Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["group"])([
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('1ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'visibility': 'visible'
                })),
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('600ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'max-height': '2000px'
                })),
                Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["animate"])('800ms ease-in-out', Object(_angular_animations__WEBPACK_IMPORTED_MODULE_0__["style"])({
                    'opacity': '1'
                }))
            ])])
    ]),
];


/***/ }),

/***/ "./src/app/company-details/components/companyinfo/companyinfo.component.html":
/*!***********************************************************************************!*\
  !*** ./src/app/company-details/components/companyinfo/companyinfo.component.html ***!
  \***********************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "\n<div class=\"comanyinfo-section w-100\" [style.padding-top.px]=\"headSpace\">\n\n  <div class=\"ui doubling stackable grid container\" id=\"container\">\n\n      <div class=\"two wide computer four wide tablet sixteen wide mobile column info-segment-ht\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 relative white-bg\">\n            <img class=\"comanyinfo-logo absolute\" [src]=\"logo\">\n        </div>\n      </div>\n      <div class=\"nine wide computer twelve wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 blue-bg\">\n          <div class=\"content\">\n              <div class=\"header color-fff ellipsis\">{{CompanyName}}</div>\n              <div class=\"description color-fff\">\n                {{aboutCompany }}\n              </div>\n              <div class=\"read-more\" #readmoretag (click)=\"readmore(readmoretag,'overview-div')\">Read More</div>\n          </div>\n        </div>\n      </div>\n\n      <div class=\"five wide computer eight wide tablet sixteen wide mobile column relative\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 blue-bg icon-in-bg doler\">\n          <div class=\"half-col w-100 d-table h-100\">\n            <div class=\"d-table-cell w-100\">\n              <div class=\"d-table m-auto\">\n                  <div class=\"opportunities-head green-color head-text\">{{currentOpp}}</div>\n                  <div class=\"opportunities-subhead head-sub-text\">Current Opportunities</div>\n              </div>\n            </div>\n          </div>\n          <div class=\"custom-vertical-divider\"></div>\n          <div class=\"half-col w-100 d-table h-100\">\n              <div class=\"d-table-cell w-100\">\n                <div class=\"d-table m-auto\">\n                    <div class=\"mrc-head color-fff pb-2\">Total MRC</div>\n                    <div class=\"opportunities-count green-color head-text\">{{mrc | currency: USD}}</div>\n                    <div class=\"opportunities-count head-sub-text green-color\">Million</div>\n                </div>\n              </div>\n            </div>\n        </div>\n      </div>\n\n      <div class=\"sixteen wide computer sixteen wide tablet sixteen wide mobile column\" id=\"custom-padd\"  [@slideInOut]=\"animationState\">\n        <div class=\"ui segment h-100 white-bg in\">\n          <div class=\"close pointer color-fff pull-right\" style=\"margin-bottom: 18px;margin-right: 4px;\"  (click)=\"readmore(readmoretag,'overview-div')\">&times;</div>\n          <app-overview [overviewData] = \"companyOverView\"></app-overview>\n        </div>\n      </div>\n\n      <div class=\"five wide computer eight wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 dark-blue-bg icon-in-bg grading\">\n          <div class=\"pull-right grading-block\">\n            <div class=\"grading-tyle pull-left color-fff\">A</div>\n            <div class=\"grading-text pull-left color-fff\">Company<br>Grading</div>\n          </div>\n        </div>\n      </div>\n      <div class=\"eleven wide computer sixteen wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 dark-blue-bg\">\n            <div class=\"ui five column grid h-100 m-0 p-0\">\n              <div class=\"column p-0 h-100 \">\n                <div class=\"w-100 d-table h-100\">\n                  <div class=\"d-table-cell w-100\">\n                    <div class=\"d-table m-auto\">\n                      <div class=\"grading-list-head color-fff\">Tier 1</div>\n                      <div class=\"grading-list-subhead color-light-blue\">Status</div>\n                    </div>\n                  </div>\n                </div>\n              </div>\n              <div class=\"column p-0 h-100\">\n                <div class=\"w-100 d-table h-100\">\n                  <div class=\"d-table-cell w-100\">\n                    <div class=\"d-table m-auto\">\n                        <div class=\"grading-list-head color-fff\">Manufacturing</div>\n                        <div class=\"grading-list-subhead color-light-blue\">Industry</div>\n                    </div>\n                  </div>\n                </div>\n              </div>\n              <div class=\"column p-0 h-100\">\n                <div class=\"w-100 d-table h-100\">\n                  <div class=\"d-table-cell w-100\">\n                    <div class=\"d-table m-auto\">\n                        <div class=\"grading-list-head color-fff\">Top X</div>\n                        <div class=\"grading-list-subhead color-light-blue\">Account RTM</div>\n                    </div>\n                  </div>\n                </div>\n              </div>\n              <div class=\"column p-0 h-100\">\n                <div class=\"w-100 d-table h-100\">\n                  <div class=\"d-table-cell w-100\">\n                    <div class=\"d-table m-auto\">\n                        <div class=\"grading-list-head color-fff\">175</div>\n                        <div class=\"grading-list-subhead color-light-blue\">Global Footprint</div>\n                    </div>\n                  </div>\n                </div>\n              </div>\n              <div class=\"column p-0 h-100\">\n                <div class=\"w-100 d-table h-100\">\n                  <div class=\"d-table-cell w-100\">\n                    <div class=\"d-table m-auto\">\n                        <div class=\"grading-list-head color-fff\">301+</div>\n                        <div class=\"grading-list-subhead color-light-blue\">Client site stats</div>\n                    </div>\n                  </div>\n                </div>\n              </div>\n            </div>\n        </div>\n      </div>\n\n\n      <div class=\"four wide computer eight wide tablet sixteen wide mobile column commonTransition expandstyle minht-180\"\n          #expandtag  id=\"custom-padd\" >\n        <div class=\"ui segment h-100 w-100 green-bg icon-in-bg expense full-bg\">\n\n          <div id=\"slideClick\" class=\"pointer thumbnailShow\" (click)=\"expandanim(expandtag,'open')\">\n            <div class=\"card-header color-fff head-common-padd  toanim\">ICT Expense</div>\n            <div class=\"card-count color-fff  toanim\">$450.56</div>\n            <div class=\"card-count-title color-fff  toanim\">Million</div>\n            <div class=\"arrow\" style=\"margin-top:14px;\">\n              <svg xmlns=\"http://www.w3.org/2000/svg\" width=\"18\" height=\"13\" viewBox=\"0 0 18 13\">\n                <defs>\n                  <style>\n                    .cls-1 {\n                      fill: #4c4c4c;\n                      fill-rule: evenodd;\n                    }\n                  </style>\n                </defs>\n                <path id=\"Forma_1_copy_15\" data-name=\"Forma 1 copy 15\" class=\"cls-1\" d=\"M12.107,0.19a0.623,0.623,0,0,0-.907,0,0.672,0.672,0,0,0,0,.923l4.6,4.73H0.622A0.641,0.641,0,0,0-.014,6.5a0.648,0.648,0,0,0,.635.662H15.8l-4.6,4.722a0.683,0.683,0,0,0,0,.933,0.623,0.623,0,0,0,.907,0L17.8,6.964a0.655,0.655,0,0,0,0-.924Z\" />\n              </svg>\n            </div>\n          </div>\n          <div id=\"slideSection\" class=\"slidehide\">\n            <div class=\"close pointer color-fff absolute top-right\" (click)=\"expandanim(expandtag,'close')\">&times;</div>\n            <app-ict [ictDatas] = \"ictData\"></app-ict>\n          </div>\n        </div>\n      </div>\n\n\n      <!-- <div class=\"four wide computer eight wide tablet sixteen wide mobile column commonTransition expandstyle minht-180\"\n          #Revenuetag  id=\"custom-padd\" >\n        <div class=\"ui segment h-100 w-100 blue-bg icon-in-bg million arrow-space full-bg\">\n\n          <div id=\"slideClick\" class=\"pointer thumbnailShow\" (click)=\"expandanim(Revenuetag,'open')\">\n            <div class=\"card-header color-fff head-common-padd  toanim\">Total Revenue</div>\n            <div class=\"card-count color-fff  toanim\">$37728</div>\n            <div class=\"card-count-title color-fff  toanim\">Million</div>\n            <div class=\"arrow\" style=\"margin-top:14px;\">\n              <svg xmlns=\"http://www.w3.org/2000/svg\" width=\"18\" height=\"13\" viewBox=\"0 0 18 13\">\n                <defs>\n                  <style>\n                    .cls-1 {\n                      fill: #4c4c4c;\n                      fill-rule: evenodd;\n                    }\n                  </style>\n                </defs>\n                <path id=\"Forma_1_copy_15\" data-name=\"Forma 1 copy 15\" class=\"cls-1\" d=\"M12.107,0.19a0.623,0.623,0,0,0-.907,0,0.672,0.672,0,0,0,0,.923l4.6,4.73H0.622A0.641,0.641,0,0,0-.014,6.5a0.648,0.648,0,0,0,.635.662H15.8l-4.6,4.722a0.683,0.683,0,0,0,0,.933,0.623,0.623,0,0,0,.907,0L17.8,6.964a0.655,0.655,0,0,0,0-.924Z\" />\n              </svg>\n            </div>\n          </div>\n          <div id=\"slideSection\" class=\"slidehide\">\n            <div class=\"close pointer color-fff absolute top-right\" (click)=\"expandanim(Revenuetag,'close')\">&times;</div>\n            <app-total-revenue></app-total-revenue>\n          </div>\n        </div>\n      </div> -->\n\n      <!-- <div class=\"four wide computer eight wide tablet sixteen wide mobile column minht-180\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 blue-bg icon-in-bg million arrow-space\">\n          <div class=\"card-header color-fff head-common-padd\">Total Revenue</div>\n          <div class=\"card-count color-fff\">$37728</div>\n          <div class=\"card-count-title color-lighter-blue\">Million</div>\n          <div class=\"arrow bottom-left absolute toanim\">\n              <svg xmlns=\"http://www.w3.org/2000/svg\" width=\"18\" height=\"13\" viewBox=\"0 0 18 13\">\n                <defs>\n                  <style>\n                    .cls-1 {\n                      fill: #4c4c4c;\n                      fill-rule: evenodd;\n                    }\n                  </style>\n                </defs>\n                <path id=\"Forma_1_copy_15\" data-name=\"Forma 1 copy 15\" class=\"cls-1\" d=\"M12.107,0.19a0.623,0.623,0,0,0-.907,0,0.672,0.672,0,0,0,0,.923l4.6,4.73H0.622A0.641,0.641,0,0,0-.014,6.5a0.648,0.648,0,0,0,.635.662H15.8l-4.6,4.722a0.683,0.683,0,0,0,0,.933,0.623,0.623,0,0,0,.907,0L17.8,6.964a0.655,0.655,0,0,0,0-.924Z\"/>\n              </svg>\n          </div>\n        </div>\n      </div> -->\n\n      <!-- <div class=\"eight wide computer eight wide tablet sixteen wide mobile column minht-180\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 blue-bg icon-in-bg sharepoint\">\n          <app-sharepoint-assets></app-sharepoint-assets>\n        </div>\n      </div> -->\n\n\n      <!-- <div class=\"sixteen wide computer sixteen wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n          <div class=\"ui segment h-100 white-bg\">\n            <app-total-revenue></app-total-revenue>\n          </div>\n        </div> -->\n<!--\n      <div class=\"ten wide computer sixteen wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 white-bg\">\n          <app-weekly-chart></app-weekly-chart>\n        </div>\n      </div> -->\n\n      <!-- <div class=\"six wide computer eight wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 white-bg\">\n          <app-recommendations></app-recommendations>\n        </div>\n      </div> -->\n\n      <!-- <div class=\"eight wide computer eight wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 blue-bg\">\n          <app-news></app-news>\n        </div>\n      </div> -->\n\n      <!-- <div class=\"eight wide computer eight wide tablet sixteen wide mobile column\" id=\"custom-padd\">\n        <div class=\"ui segment h-100 green-bg\">\n          <app-swotanalysi></app-swotanalysi>\n        </div>\n      </div> -->\n\n  </div>\n\n  <!-- <div class=\"ui doubling stackable grid container\" id=\"container\">\n    <div class=\"sixteen wide column\" id=\"custom-padd\">\n      <app-map></app-map>\n    </div>\n  </div> -->\n\n</div>\n"

/***/ }),

/***/ "./src/app/company-details/components/companyinfo/companyinfo.component.ts":
/*!*********************************************************************************!*\
  !*** ./src/app/company-details/components/companyinfo/companyinfo.component.ts ***!
  \*********************************************************************************/
/*! exports provided: CompanyinfoComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyinfoComponent", function() { return CompanyinfoComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../../shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
/* harmony import */ var _animations_animations__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./../animations/animations */ "./src/app/company-details/components/animations/animations.ts");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _services_company_details_service__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ../../services/company-details.service */ "./src/app/company-details/services/company-details.service.ts");
/* harmony import */ var _shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! ../../../shared/services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};






var CompanyinfoComponent = /** @class */ (function () {
    function CompanyinfoComponent(route, companyDetailsService, router, common, opService) {
        this.route = route;
        this.companyDetailsService = companyDetailsService;
        this.router = router;
        this.common = common;
        this.opService = opService;
        this.animationState = 'out';
        this.aboutCompany = "";
        this.CompanyName = "";
        this.companyOverView = {};
        this.logo = "";
        this.currentOpp = "";
        this.mrc = "";
        this.allData = { "user_statistics": {}, "companies": [] };
        // this.ApiData.getoverviewdata().subscribe(data => {
        //   this.CompanyName = data['company_name'];
        //   this.aboutCompany = data['company_data']['overview']['summarized_description'];
        // });
    }
    CompanyinfoComponent.prototype.ngOnInit = function () {
        var _this = this;
        this.winHT = window.innerHeight;
        this.winWT = window.innerWidth;
        this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
        if (this.winWT <= 768) {
            this.headSpace = this.headerHt + 30;
        }
        else {
            this.headSpace = this.headerHt;
        }
        this.classAddRemovefun('segment', 'add');
        //get routing parameters
        this.route.params.subscribe(function (params) {
            if (params['id']) {
                _this.companyDetailsService.sendInit({ "query": "", "account_id": params['id'] });
                _this.opSubscription = _this.opService.getInit().subscribe(function (msg) {
                    _this.common.showloader = false;
                    _this.allData = msg;
                    if (msg && msg.hasOwnProperty('companies') && msg.companies.length) {
                        //store in local storage
                        localStorage.setItem("searchData", JSON.stringify(msg));
                        _this.router.navigate(['/']);
                    }
                });
                //get overview of company
                _this.opSubscription = _this.companyDetailsService.getOverview().subscribe(function (msg) {
                    // this.common.showloader = false;
                    // this.allData = msg;
                    _this.companyOverView = msg;
                    if (msg && msg.hasOwnProperty('company_name')) {
                        _this.CompanyName = msg.company_name;
                    }
                    if (msg && msg.hasOwnProperty('company_data') && msg.company_data.hasOwnProperty('overview') && msg.company_data.overview.hasOwnProperty('summarized_description')) {
                        _this.aboutCompany = msg.company_data.overview.summarized_description;
                    }
                });
                //to get logo & opportunuty details
                _this.opSubscription = _this.companyDetailsService.getLogo().subscribe(function (msg) {
                    _this.logo = msg.logo_path;
                    _this.currentOpp = msg.opportunities_in_pipelines;
                    _this.mrc = msg.mrc;
                });
                //to get ICT data
                _this.opSubscription = _this.companyDetailsService.getIctData().subscribe(function (msg) {
                    console.log("msg", msg);
                    if (msg && msg.hasOwnProperty('ict_data')) {
                        _this.ictData = msg.ict_data;
                    }
                });
            }
            else {
                _this.router.navigate(['/']);
            }
        });
        // tslint:disable-next-line:max-line-length
    };
    CompanyinfoComponent.prototype.readmore = function (readmoretag, divName) {
        if (!this.readmoreclick) {
            readmoretag.innerText = 'Read Less';
            this.readmoreclick = true;
        }
        else {
            readmoretag.innerText = 'Read More';
            this.readmoreclick = false;
        }
        if (divName === 'overview-div') {
            this.animationState = this.animationState === 'out' ? 'in' : 'out';
        }
    };
    CompanyinfoComponent.prototype.expandanim = function (expandtag, type) {
        if (type === 'open') {
            expandtag.id = 'makefull';
            // console.dir(expandtag.previousElementSibling.style.display = "none")
            // console.dir(expandtag.nextElementSibling.style.display = "none")
            setTimeout(function () {
                expandtag.children[0].firstChild.classList.remove('thumbnailShow');
                expandtag.children[0].firstChild.classList.add('thumbnailHide');
                expandtag.children[0].lastChild.style.display = 'block';
                setTimeout(function () {
                    expandtag.children[0].firstChild.style.display = 'none';
                }, 100);
                setTimeout(function () {
                    expandtag.children[0].lastChild.classList.remove('slidehide');
                    expandtag.children[0].lastChild.classList.add('slideshow');
                }, 300);
            }, 300);
        }
        if (type === 'close') {
            expandtag.children[0].lastChild.classList.remove('slideshow');
            expandtag.children[0].lastChild.classList.add('slidehide');
            setTimeout(function () {
                expandtag.id = 'custom-padd';
                // console.dir(expandtag.previousElementSibling.style.display = "block")
                // console.dir(expandtag.nextElementSibling.style.display = "block")
                setTimeout(function () {
                    expandtag.children[0].lastChild.style.display = 'none';
                    expandtag.children[0].firstChild.classList.remove('thumbnailHide');
                    expandtag.children[0].firstChild.classList.add('thumbnailShow');
                }, 300);
                setTimeout(function () {
                    expandtag.children[0].firstChild.style.display = 'block';
                }, 100);
            }, 400);
        }
    };
    CompanyinfoComponent.prototype.classAddRemovefun = function (classname, type) {
        var animCards = document.getElementsByClassName(classname);
        for (var i = 0; i < animCards.length; i++) {
            if (type === 'add') {
                this.addClass(animCards[i], i, classname);
            }
            if (type === 'remove') {
                this.removeClass(animCards[i], i, classname);
            }
        }
    };
    CompanyinfoComponent.prototype.addClass = function (el, i, classname) {
        setTimeout(function () {
            if (classname === 'segment') {
                el.classList.add('in');
            }
        }, 60 * i);
    };
    CompanyinfoComponent.prototype.removeClass = function (el, i, classname) {
        setTimeout(function () {
            if (classname === 'segment') {
                el.classList.remove('in');
            }
        }, 60 * i);
    };
    CompanyinfoComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-companyinfo',
            template: __webpack_require__(/*! ./companyinfo.component.html */ "./src/app/company-details/components/companyinfo/companyinfo.component.html"),
            animations: [_animations_animations__WEBPACK_IMPORTED_MODULE_2__["SlideInOutAnimation"]]
        }),
        __metadata("design:paramtypes", [_angular_router__WEBPACK_IMPORTED_MODULE_3__["ActivatedRoute"], _services_company_details_service__WEBPACK_IMPORTED_MODULE_4__["CompanyDetailsService"], _angular_router__WEBPACK_IMPORTED_MODULE_3__["Router"], _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__["CommonServiceService"], _shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_5__["OpportunitiesService"]])
    ], CompanyinfoComponent);
    return CompanyinfoComponent;
}());



/***/ }),

/***/ "./src/app/company-details/components/ict/ict.component.html":
/*!*******************************************************************!*\
  !*** ./src/app/company-details/components/ict/ict.component.html ***!
  \*******************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "\n<div>\n\n  <!-- <div class=\"ui two column grid\" *ngIf=\"showChart\">\n    <div class=\"column \" >\n    <div class=\"card-header color-black head-common-padd\">\n        <span class=\"color-light-red\">Expenditure By Function</span>\n    </div>\n    <div class=\"baseChartstyle \">\n        <canvas baseChart\n                    [data]=\"functionChartData\"\n                    [chartType]=\"doughnutChartType\"\n                    (chartHover)=\"chartHovered($event)\"\n                    [options]=\"doughnutChartOptions\"\n                    [legend]=\"doughnutChartLegend\"\n                    (chartClick)=\"chartClicked($event)\"></canvas>\n    </div>\n    </div>\n    <div class=\"column\">\n        <div class=\"card-header color-black head-common-padd\">\n        <span class=\"color-light-red\">Expenditure By Channel</span>\n        </div>\n        <div class=\"baseChartstyle\">\n        <canvas baseChart\n                    [data]=\"channelChartData\"\n                    [chartType]=\"doughnutChartType\"\n                    (chartHover)=\"chartHovered($event)\"\n                    [options]=\"doughnutChartOptions\"\n                    [legend]=\"doughnutChartLegend\"\n                    (chartClick)=\"chartClicked($event)\"></canvas>\n        </div>\n    </div>\n</div> -->\n\n<div class=\"ui one column grid\">\n      <div class=\"column\">\n          <div class=\"card-header color-black head-common-padd\">\n            <span class=\"color-light-red\">Expenditure By Segment</span>\n          </div>\n          <table class=\"ui celled table\">\n            <thead>\n              <tr>\n                <th width=\"20%\">\n                    <h5>US$M</h5>\n                </th>\n                <th width=\"30%\">\n                    <h5>Segments</h5>\n                </th>\n                <th width=\"20%\">\n                    <h5>US$M</h5>\n                </th>\n                <th width=\"30%\">\n                    <h5>Sub-Segments</h5>\n                </th>\n              </tr>\n            </thead>\n            <tbody>\n\n              <!-- <tr *ngFor=\"let item of ictDatas.company_data.bySegment.CommunicationsServices.subSegment; index as i\">\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.CommunicationsServices.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.CommunicationsServices.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.CommunicationsServices.subSegment.length\" *ngIf=\"i == 0\">\n                    Communications Services\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                   {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngFor=\"let item of ictData.company_data.bySegment.Consulting.subSegment; index as i\">\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Consulting.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.Consulting.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Consulting.subSegment.length\" *ngIf=\"i == 0\">\n                    Consulting\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                    {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngFor=\"let item of ictData.company_data.bySegment.Hardware.subSegment; index as i\">\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Hardware.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.Hardware.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Hardware.subSegment.length\" *ngIf=\"i == 0\">\n                    Hardware\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                    {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngFor=\"let item of ictData.company_data.bySegment.ITservices.subSegment; index as i\">\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.ITservices.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.ITservices.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.ITservices.subSegment.length\" *ngIf=\"i == 0\">\n                    IT Services\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                    {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngFor=\"let item of ictData.company_data.bySegment.Software.subSegment; index as i\">\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Software.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.Software.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Software.subSegment.length\" *ngIf=\"i == 0\">\n                    Software\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                    {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngFor=\"let item of ictData.company_data.bySegment.Other.subSegment; index as i\" >\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Other.subSegment.length\" *ngIf=\"i == 0\">\n                    {{ictData.company_data.bySegment.Other.value}}\n                </td>\n                <td [attr.rowspan]=\"ictData.company_data.bySegment.Other.subSegment.length\" *ngIf=\"i == 0\">\n                    Other\n                </td>\n                <td style=\"border-left: 1px solid rgba(34,36,38,.1);\">\n                    {{item.value}}\n                </td>\n                <td>\n                    {{item.name}}\n                </td>\n              </tr> -->\n\n              <!-- <tr *ngIf=\"ictData.company_data.bySegment.Other.subSegment.length == 0\">\n                  <td [attr.rowspan]=\"ictData.company_data.bySegment.Other.subSegment.length\" *ngIf=\"i == 0\">\n                      {{ictData.company_data.bySegment.Other.value}}\n                  </td>\n                  <td [attr.rowspan]=\"ictData.company_data.bySegment.Other.subSegment.length\" *ngIf=\"i == 0\">\n                      Other\n                  </td>\n                  <td>\n                      -\n                  </td>\n                  <td>\n                      -\n                  </td>\n                </tr> -->\n\n            </tbody>\n          </table>\n      </div>\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/company-details/components/ict/ict.component.ts":
/*!*****************************************************************!*\
  !*** ./src/app/company-details/components/ict/ict.component.ts ***!
  \*****************************************************************/
/*! exports provided: IctComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "IctComponent", function() { return IctComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};

var IctComponent = /** @class */ (function () {
    function IctComponent() {
        this.Labelsist = [];
        this.list = [];
        this.channelChartLabels = [];
        this.channelChartData = [];
        this.functionChartLabels = [];
        this.functionChartData = [];
        // tslint:disable-next-line:no-inferrable-types
        this.doughnutChartType = 'doughnut';
        this.doughnutChartOptions = { responsive: true };
        // tslint:disable-next-line:no-inferrable-types
        this.doughnutChartLegend = true;
        this.showChart = false;
    }
    IctComponent.prototype.ngOnChanges = function () {
        if (this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byFunction')) {
            console.log("hello1");
            var functionList = this.ictDatas.company_data.byFunction;
            // this.channelDataInit(functionList);
            this.functionDataInit(functionList);
        }
    };
    IctComponent.prototype.ngOnInit = function () {
        this.showChart = false;
        // this.apidata.getIctData().subscribe(
        //   (data) => {
        //     this.ictDatas = data;
        //     // console.log(this.ictDatas);
        //       for (let i = 0; i < this.ictDatas.length; i++) {
        //         // tslint:disable-next-line:prefer-const
        //         let channelList = this.ictDatas[i].company_data.byChannel ;
        //         // tslint:disable-next-line:prefer-const
        //         let functionList  =   this.ictDatas[i].company_data.byFunction;
        //         this.channelDataInit(channelList);
        //         this.functionDataInit(functionList);
        //       }
        //   });
    };
    IctComponent.prototype.channelDataInit = function (e) {
        for (var j = 0; j < e.length; j++) {
            this.channelChartLabels.push(e[j].name);
            this.channelChartData.push(e[j].y);
        }
    };
    IctComponent.prototype.functionDataInit = function (e) {
        for (var j = 0; j < e.length; j++) {
            this.functionChartLabels.push(e[j].name);
            this.functionChartData.push(e[j].y.toString());
        }
        console.log("helloq", this.functionChartData);
        this.showChart = true;
    };
    IctComponent.prototype.chartClicked = function (e) {
        console.log(e);
    };
    IctComponent.prototype.chartHovered = function (e) {
        console.log(e);
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], IctComponent.prototype, "ictDatas", void 0);
    IctComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-ict',
            template: __webpack_require__(/*! ./ict.component.html */ "./src/app/company-details/components/ict/ict.component.html")
        }),
        __metadata("design:paramtypes", [])
    ], IctComponent);
    return IctComponent;
}());



/***/ }),

/***/ "./src/app/company-details/components/overview/overview.component.html":
/*!*****************************************************************************!*\
  !*** ./src/app/company-details/components/overview/overview.component.html ***!
  \*****************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "\n  <div>\n\n    <table class=\"ui celled striped table\">\n        <thead>\n            <tr>\n                <th colspan=\"3\">\n                    <div class=\"ui header card-header\"><span class=\"color-light-red\">Company Overview</span></div>\n                </th>\n            </tr>\n        </thead>\n        <tbody>\n\n          <tr>\n            <td class=\"collapsing\"><h5>source Name</h5></td>\n            <td>{{overviewData.source_name}}</td>\n            <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n            </td>\n          </tr>\n\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['source_link'])\">\n            <td class=\"collapsing\"><h5>Source Link</h5></td>\n            <td>\n                <div class=\"ui list\">\n                  <div class=\"item\" *ngFor=\"let link of overviewData.company_data.source_link\">\n                    <i class=\"linkify icon\"></i>\n                    <div class=\"content\">\n                      <a  href=\"{{link}}\">{{link}}</a>\n                    </div>\n                  </div>\n                </div>\n            </td>\n            <td class=\"thumbs-td-wt\">\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n            </td>\n          </tr>\n          <tr>\n            <td class=\"collapsing\"><h5>company Name</h5></td>\n            <td>{{overviewData.company_name}}</td>\n            <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n            </td>\n          </tr>\n          <!-- <tr>\n            <td class=\"collapsing\"><h5>company Id</h5></td>\n            <td>{{overviewData.company_id}}</td>\n            <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr> -->\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['website'])\">\n            <td class=\"collapsing\"><h5>Website</h5></td>\n            <td>{{ overviewData.company_data.overview.website }}</td>\n            <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['description'])\">\n              <td class=\"collapsing\"><h5>Description</h5></td>\n              <td>{{overviewData.company_data.overview.description}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['employees'])\">\n              <td class=\"collapsing\"><h5>Employees</h5></td>\n              <td>{{overviewData.company_data.overview.employees}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['headquarter'])\">\n              <td class=\"collapsing\"><h5>Headquarter</h5></td>\n              <td>{{overviewData.company_data.overview.headquarter}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['founded'])\">\n              <td class=\"collapsing\"><h5>Founded</h5></td>\n              <td>{{overviewData.company_data.overview.founded}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['duns'])\">\n              <td class=\"collapsing\"><h5>Duns</h5></td>\n              <td>{{overviewData.company_data.overview.duns}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['address'])\">\n              <td class=\"collapsing\"><h5>Address</h5></td>\n              <td>{{overviewData.company_data.overview.address}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['geographic_presence'])\">\n              <td class=\"collapsing\"><h5>Geographic Presence</h5></td>\n              <td>{{overviewData.company_data.overview.geographic_presence}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n                </td>\n          </tr>\n          <tr *ngIf=\"(overviewData['company_data'] && overviewData['company_data']['overview'] && overviewData['company_data']['overview']['class'])\">\n              <td class=\"collapsing\"><h5>Class</h5></td>\n              <td>{{overviewData.company_data.overview.class}}</td>\n              <td>\n                <button class=\"ui icon button thumbs-icon\" style=\"margin-bottom:10px\">\n                    <i class=\"thumbs up icon\"></i>\n                </button>\n                <button class=\"ui icon button thumbs-icon\">\n                    <i class=\"thumbs down icon\"></i>\n                </button>\n              </td>\n          </tr>\n        </tbody>\n      </table>\n</div>\n\n<!--\n<ul class=\"sixteen wide column\" >\n    <ng-template #recursiveList let-list>\n        <li *ngFor=\"let item of list\">\n        {{item.name}}\n        <div *ngIf=\"item.children\">\n            <ul *ngIf=\"item.children.length > 0\">\n                <ng-container *ngTemplateOutlet=\"recursiveList; context:{ $implicit: item.children }\">\n                </ng-container>\n            </ul>\n        </div>\n        </li>\n    </ng-template>\n    <ng-container *ngTemplateOutlet=\"recursiveList; context:{ $implicit: list }\"></ng-container>\n</ul>\n\n-->\n"

/***/ }),

/***/ "./src/app/company-details/components/overview/overview.component.ts":
/*!***************************************************************************!*\
  !*** ./src/app/company-details/components/overview/overview.component.ts ***!
  \***************************************************************************/
/*! exports provided: OverviewComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "OverviewComponent", function() { return OverviewComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};

var OverviewComponent = /** @class */ (function () {
    // overviewDatas:any;
    function OverviewComponent() {
        this.templist = [];
        this.list = [];
    }
    OverviewComponent.prototype.ngOnInit = function () {
        // this.overviewDatas = [this.overView];
        // console.log("overview",this.overView);
        // this.apidata.getoverviewdata().subscribe(
        //   (data) => {
        //       this.overviewDatas = [data];
        //       console.log(data['company_data']['overview']['subsidiary'][''])
        //       // for (let i = 0; i < this.overviewDatas.length; i++) {
        //       //   // tslint:disable-next-line:prefer-const
        //       //   let temp = this.overviewDatas[i].company_data.overview.subsidiary.children;
        //       //   for (let j = 0; j < temp.length; j++) {
        //       //     this.templist.push(temp[j]);
        //       //   }
        //       // }
        //       this.list = this.templist;
        //       },
        //       error => console.log(error),
        //       () => console.log('Done')
        // );
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], OverviewComponent.prototype, "overviewData", void 0);
    OverviewComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-overview',
            template: __webpack_require__(/*! ./overview.component.html */ "./src/app/company-details/components/overview/overview.component.html")
        }),
        __metadata("design:paramtypes", [])
    ], OverviewComponent);
    return OverviewComponent;
}());



/***/ }),

/***/ "./src/app/company-details/services/company-details.service.ts":
/*!*********************************************************************!*\
  !*** ./src/app/company-details/services/company-details.service.ts ***!
  \*********************************************************************/
/*! exports provided: CompanyDetailsService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsService", function() { return CompanyDetailsService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var rxjs_operators__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! rxjs/operators */ "./node_modules/rxjs/_esm5/operators/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var CompanyDetailsService = /** @class */ (function () {
    function CompanyDetailsService(socket) {
        this.socket = socket;
    }
    //get company overview
    CompanyDetailsService.prototype.getOverview = function () {
        return this.socket
            .fromEvent("tata_overview_to_ui")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    //get company logo
    CompanyDetailsService.prototype.getLogo = function () {
        return this.socket
            .fromEvent("logo_and_opp_to_ui")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    //get company ICT data
    CompanyDetailsService.prototype.getIctData = function () {
        return this.socket
            .fromEvent("tata_ict_to_ui")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    CompanyDetailsService.prototype.sendInit = function (query) {
        this.socket.emit("send_query", query);
    };
    CompanyDetailsService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], CompanyDetailsService);
    return CompanyDetailsService;
}());



/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.css":
/*!*************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.css ***!
  \*************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.html":
/*!**************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.html ***!
  \**************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui row\" *ngIf=\"(companies.length)\">\n    <div class=\"ui one column grid mx-0\">\n      <h1 class=\"account-title column\">{{title}}</h1>\n    </div>\n    <div class=\"doubling stackable three column ui grid mx-0\">\n\n      <div class=\"column card-anm\" #columnAnim1 id=\"custom-padd\" *ngFor=\"let accountData of companies\">\n          <div class=\"search-result-block bg-fff rounded w-100 pull-left\" (click)=\"onCardClick(columnAnim1,accountData)\">\n            <div class=\"search-top-section w-100 pull-left search-common-padd\">\n                <div class=\"pull-left search-company-logo\">\n                  <img [src]=\"accountData.logo_path\" class=\"w-100 d-inline-block\" alt=\"img\">\n                </div>\n                <div class=\"pull-right notification relative\" *ngIf=\"accountData.notification\">\n                  <a class=\"ui mini empty circular label absolute custom-notice-dot\" [ngClass]=\"(accountData.notificationstate=='active')?'green':'red'\"></a>\n                  <i class=\"bell icon\"></i>\n                </div>\n              </div>\n              <div class=\"search-middle-section search-common-padd w-100 pull-left\">\n                <div class=\"account-head-val search-heads-vall ellipsis\">{{accountData.account_name}}</div>\n              </div>\n              <div class=\"search-bottom-section w-100 pull-left\">\n                <div class=\"opportunties-head-val search-heads-vall search-heads-vall-num\">{{accountData.opportunities_in_pipelines}}</div>\n                <div class=\"opportunties-head search-heads\">Opportunties</div>\n              </div>\n              <!-- <div class=\"search-result-arrow pull-right\"></div> -->\n              <div class=\"arrow bottom-right absolute black hover-blue\"><svg height=\"13\" viewBox=\"0 0 18 13\" width=\"18\" xmlns=\"http://www.w3.org/2000/svg\"><defs><style> .cls-1 { fill: #4c4c4c; fill-rule: evenodd; } </style></defs><path class=\"cls-1\" d=\"M12.107,0.19a0.623,0.623,0,0,0-.907,0,0.672,0.672,0,0,0,0,.923l4.6,4.73H0.622A0.641,0.641,0,0,0-.014,6.5a0.648,0.648,0,0,0,.635.662H15.8l-4.6,4.722a0.683,0.683,0,0,0,0,.933,0.623,0.623,0,0,0,.907,0L17.8,6.964a0.655,0.655,0,0,0,0-.924Z\" data-name=\"Forma 1 copy 15\" id=\"Forma_1_copy_15\"></path></svg></div>\n          </div>\n        </div>\n\n\n    </div>\n  </div>\n"

/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.ts":
/*!************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.ts ***!
  \************************************************************************/
/*! exports provided: AccountNameComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AccountNameComponent", function() { return AccountNameComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var AccountNameComponent = /** @class */ (function () {
    function AccountNameComponent(router) {
        this.router = router;
        this.title = "Account Name";
        this.pageIsOpen = false;
    }
    AccountNameComponent.prototype.ngOnInit = function () {
        this.windowWidth = window.innerWidth;
        this.windowHeight = window.innerHeight;
        this.cover = document.getElementById('cover');
    };
    /* When a card is clicked */
    AccountNameComponent.prototype.onCardClick = function (card, accountData) {
        var _this = this;
        this.currentCard = card;
        this.animateOutCard();
        setTimeout(function () {
            _this.animateCoverUp(_this.currentCard);
        }, 200);
        setTimeout(function () {
            _this.router.navigate(['/company-details/' + accountData.account_id]);
        }, 500);
    };
    AccountNameComponent.prototype.animateCoverUp = function (card) {
        var _this = this;
        var cardPosition = card.getBoundingClientRect();
        var cardStyle = getComputedStyle(card);
        this.setCoverPosition(cardPosition);
        this.setCoverColor(cardStyle);
        this.scaleCoverToFillWindow(cardPosition);
        setTimeout(function () {
            window.scroll(0, 0);
            _this.pageIsOpen = true;
        }, 300);
    };
    AccountNameComponent.prototype.setCoverPosition = function (cardPosition) {
        this.cover.style.left = cardPosition.left + 'px';
        this.cover.style.top = cardPosition.top + 'px';
        this.cover.style.width = cardPosition.width + 'px';
        this.cover.style.height = cardPosition.height + 'px';
    };
    AccountNameComponent.prototype.setCoverColor = function (cardStyle) {
        this.cover.style.backgroundColor = cardStyle.backgroundColor;
    };
    AccountNameComponent.prototype.scaleCoverToFillWindow = function (cardPosition) {
        var scaleX = this.windowWidth / cardPosition.width;
        var scaleY = this.windowHeight / cardPosition.height;
        var offsetX = (this.windowWidth / 2 - cardPosition.width / 2 - cardPosition.left) / scaleX;
        var offsetY = (this.windowHeight / 2 - cardPosition.height / 2 - cardPosition.top) / scaleY;
        this.cover.style.transform = 'scaleX(' + scaleX + ') scaleY(' + scaleY + ') translate3d(' + (offsetX) + 'px, ' + (offsetY) + 'px, 0px)';
    };
    AccountNameComponent.prototype.resize = function () {
        if (this.pageIsOpen) {
            var cardPosition = this.cover.getBoundingClientRect();
            this.setCoverPosition(cardPosition);
            this.scaleCoverToFillWindow(cardPosition);
        }
        this.windowWidth = window.innerWidth;
        this.windowHeight = window.innerHeight;
    };
    AccountNameComponent.prototype.animateOutCard = function () {
        var animCards = document.getElementsByClassName('card-anm');
        for (var i = 0; i < animCards.length; i++) {
            this.addClass(animCards[i]);
        }
    };
    AccountNameComponent.prototype.addClass = function (el) {
        setTimeout(function () {
            el.classList.add('out');
        }, 100);
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], AccountNameComponent.prototype, "companies", void 0);
    AccountNameComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-account-name',
            template: __webpack_require__(/*! ./account-name.component.html */ "./src/app/home/components/account-name/account-name.component.html"),
            styles: [__webpack_require__(/*! ./account-name.component.css */ "./src/app/home/components/account-name/account-name.component.css")]
        }),
        __metadata("design:paramtypes", [_angular_router__WEBPACK_IMPORTED_MODULE_1__["Router"]])
    ], AccountNameComponent);
    return AccountNameComponent;
}());



/***/ }),

/***/ "./src/app/home/components/home/home.component.css":
/*!*********************************************************!*\
  !*** ./src/app/home/components/home/home.component.css ***!
  \*********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/home/components/home/home.component.html":
/*!**********************************************************!*\
  !*** ./src/app/home/components/home/home.component.html ***!
  \**********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div id=\"cover\" class=\"cover\"></div>\n<div class=\"search-result-section w-100\" [style.padding-top.px]=\"headSpace\">\n    <div class=\"ui container home-padd\" id=\"container\">\n      <app-opportunities [opportunitie]=\"allData.user_statistics\"></app-opportunities>\n      <app-account-name [companies]=\"allData.companies\"></app-account-name>\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/home/components/home/home.component.ts":
/*!********************************************************!*\
  !*** ./src/app/home/components/home/home.component.ts ***!
  \********************************************************/
/*! exports provided: HomeComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeComponent", function() { return HomeComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../../shared/services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../../shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};




var HomeComponent = /** @class */ (function () {
    function HomeComponent(opService, common, route) {
        this.opService = opService;
        this.common = common;
        this.route = route;
        this.title = 'ASMI';
        this.allData = { "user_statistics": {}, "companies": [] };
        this.opportunitie = { "opportunities_in_pipelines": {}, "total": {} };
    }
    HomeComponent.prototype.ngOnDestroy = function () {
        if (this.opSubscription) {
            this.opSubscription.unsubscribe();
        }
    };
    HomeComponent.prototype.ngOnInit = function () {
        var _this = this;
        this.winHT = window.innerHeight;
        this.winWT = window.innerWidth;
        this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
        this.resultHT = this.winHT - this.headerHt;
        if (this.winWT <= 768) {
            this.headSpace = this.headerHt + 30;
        }
        else {
            this.headSpace = this.headerHt;
        }
        //check already present in localstorage
        if (localStorage.getItem("searchData")) {
            this.allData = JSON.parse(localStorage.getItem("searchData"));
            localStorage.removeItem("searchData");
        }
        else {
            this.opService.sendInit({});
            // this.common.showloader = fa;
            this.opSubscription = this.opService.getInit().subscribe(function (msg) {
                _this.common.showloader = false;
                _this.allData = msg;
            });
        }
    };
    HomeComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-home',
            template: __webpack_require__(/*! ./home.component.html */ "./src/app/home/components/home/home.component.html"),
            styles: [__webpack_require__(/*! ./home.component.css */ "./src/app/home/components/home/home.component.css")]
        }),
        __metadata("design:paramtypes", [_shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__["OpportunitiesService"],
            _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__["CommonServiceService"],
            _angular_router__WEBPACK_IMPORTED_MODULE_3__["ActivatedRoute"]])
    ], HomeComponent);
    return HomeComponent;
}());



/***/ }),

/***/ "./src/app/home/home-routing.module.ts":
/*!*********************************************!*\
  !*** ./src/app/home/home-routing.module.ts ***!
  \*********************************************/
/*! exports provided: HomeRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeRoutingModule", function() { return HomeRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _components_home_home_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/home/home.component */ "./src/app/home/components/home/home.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};



var routes = [
    { path: "", component: _components_home_home_component__WEBPACK_IMPORTED_MODULE_2__["HomeComponent"] }
];
var HomeRoutingModule = /** @class */ (function () {
    function HomeRoutingModule() {
    }
    HomeRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"].forRoot(routes, { useHash: true })],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"]]
        })
    ], HomeRoutingModule);
    return HomeRoutingModule;
}());



/***/ }),

/***/ "./src/app/home/home.module.ts":
/*!*************************************!*\
  !*** ./src/app/home/home.module.ts ***!
  \*************************************/
/*! exports provided: HomeModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeModule", function() { return HomeModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_account_name_account_name_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/account-name/account-name.component */ "./src/app/home/components/account-name/account-name.component.ts");
/* harmony import */ var _home_routing_module__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! .//home-routing.module */ "./src/app/home/home-routing.module.ts");
/* harmony import */ var _components_home_home_component__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./components/home/home.component */ "./src/app/home/components/home/home.component.ts");
/* harmony import */ var _shared_shared_module__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! ../shared/shared.module */ "./src/app/shared/shared.module.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};






var HomeModule = /** @class */ (function () {
    function HomeModule() {
    }
    HomeModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _home_routing_module__WEBPACK_IMPORTED_MODULE_3__["HomeRoutingModule"],
                _shared_shared_module__WEBPACK_IMPORTED_MODULE_5__["SharedModule"]
            ],
            declarations: [_components_account_name_account_name_component__WEBPACK_IMPORTED_MODULE_2__["AccountNameComponent"], _components_home_home_component__WEBPACK_IMPORTED_MODULE_4__["HomeComponent"]]
        })
    ], HomeModule);
    return HomeModule;
}());



/***/ }),

/***/ "./src/app/shared/components/header/header.component.html":
/*!****************************************************************!*\
  !*** ./src/app/shared/components/header/header.component.html ***!
  \****************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"header-section\">\n    <div class=\"ui container\" id=\"container\">\n      <div id=\"custom-padd\">\n          <div class=\"custom-menu-style w-100 text-center\">\n            <div class=\"pull-left logo-custom\">\n              <img [src]=\"logo_path\">\n            </div>\n            <div class=\"custom-search-box d-inline-block\">\n              <div class=\"ui left icon input  search-block d-inline-block w-100\">\n                <input type=\"text\" id=\"search-box\" #query placeholder=\"Search by company\" (keyup)=\"sendQuery($event,query);\">\n                <i class=\"search icon menu-search-icon\"></i>\n              </div>\n            </div>\n            <div class=\"pull-right user-detail\">\n              <button class=\"ui grey basic button  white\" id=\"generate-report-btn\" *ngIf = \"location == '/Companyinfo' \">Generate report</button>\n              <a class=\"ui black large circular label\">{{userName}}</a>\n            </div>\n          </div>\n      </div>\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/shared/components/header/header.component.ts":
/*!**************************************************************!*\
  !*** ./src/app/shared/components/header/header.component.ts ***!
  \**************************************************************/
/*! exports provided: HeaderComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HeaderComponent", function() { return HeaderComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _services_header_service_header_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../services/header-service/header.service */ "./src/app/shared/services/header-service/header.service.ts");
/* harmony import */ var _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ../../services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};




var HeaderComponent = /** @class */ (function () {
    function HeaderComponent(router, _routerAct, headerService, common) {
        this.router = router;
        this._routerAct = _routerAct;
        this.headerService = headerService;
        this.common = common;
    }
    HeaderComponent.prototype.ngOnInit = function () {
        var _this = this;
        // this.logo_path = "../assets/images/asmi-logo.png";
        this.logo_path = __webpack_require__(/*! ../../../../assets/images/asmi-logo.png */ "./src/assets/images/asmi-logo.png");
        this.userName = "A";
        this.router.events.subscribe(function (events) { if (events instanceof _angular_router__WEBPACK_IMPORTED_MODULE_1__["NavigationEnd"]) {
            _this.location = events.url;
        } });
    };
    HeaderComponent.prototype.sendQuery = function (event, query) {
        if (event.keyCode == 13 && !this.common.isEmpty(query)) {
            var data = { "query": query.value };
            this.headerService.sendQuery(data);
        }
    };
    HeaderComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-header',
            template: __webpack_require__(/*! ./header.component.html */ "./src/app/shared/components/header/header.component.html"),
        }),
        __metadata("design:paramtypes", [_angular_router__WEBPACK_IMPORTED_MODULE_1__["Router"],
            _angular_router__WEBPACK_IMPORTED_MODULE_1__["ActivatedRoute"],
            _services_header_service_header_service__WEBPACK_IMPORTED_MODULE_2__["HeaderService"],
            _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__["CommonServiceService"]])
    ], HeaderComponent);
    return HeaderComponent;
}());



/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.css":
/*!*****************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.css ***!
  \*****************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.html":
/*!******************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.html ***!
  \******************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui row\" *ngIf=\"((opportunitie | json) !== '{}')\">\n    <div class=\"doubling stackable three column ui grid mx-0\">\n    <div class=\"column card-anm\" id=\"custom-padd\">\n        <div class=\"opportunities-secton w-100\">\n          <div class=\"total-opportunities-secton rounded common-opportunities-style w-100 \">\n            <div class=\"ui two column grid m-0\">\n              <div class=\"column p-0 m-0\">\n                <div class=\"opportunities-count opportunities-common-style search-heads-vall color-light-red \">{{opportunitie.opportunities_in_pipelines.count}}</div>\n                <div class=\"opportunities-count-head search-heads opportunities-min-ht color-fff\">Opportunities in pipeline</div>\n              </div>\n              <div class=\"column p-0 m-0\">\n                <div class=\"opportunities-value opportunities-common-style search-heads-vall\"\n                  [ngClass]=\"'color-light-red'\" >\n                      {{opportunitie.opportunities_in_pipelines.mrc | currency: 'USD'}}\n                </div>\n                <div class=\"opportunities-value-head search-heads opportunities-min-ht color-light-green\"\n                  [ngClass]=\"'color-light-red'\" >\n                  Million\n                </div>\n              </div>\n            </div>\n          </div>\n        </div>\n      </div>\n\n      <div class=\"column card-anm\" id=\"custom-padd\">\n          <div class=\"opportunities-secton w-100\">\n            <div class=\"total-opportunities-secton rounded common-opportunities-style w-100 \">\n              <div class=\"ui two column grid m-0\">\n                <div class=\"column p-0 m-0\">\n                  <div class=\"opportunities-count opportunities-common-style search-heads-vall color-light-green \">{{opportunitie.total.count}}</div>\n                  <div class=\"opportunities-count-head search-heads opportunities-min-ht color-fff\">Total Opportunities</div>\n                </div>\n                <div class=\"column p-0 m-0\">\n                  <div class=\"opportunities-value opportunities-common-style search-heads-vall\"\n                    [ngClass]=\"'color-light-green'\" >\n                        {{opportunitie.total.mrc | currency: 'USD'}}\n                  </div>\n                  <div class=\"opportunities-value-head search-heads opportunities-min-ht color-light-green\"\n                    [ngClass]=\"'color-light-green'\" >\n                    Million\n                  </div>\n                </div>\n              </div>\n            </div>\n          </div>\n        </div>\n\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.ts":
/*!****************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.ts ***!
  \****************************************************************************/
/*! exports provided: OpportunitiesComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "OpportunitiesComponent", function() { return OpportunitiesComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
/* harmony import */ var _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};




var OpportunitiesComponent = /** @class */ (function () {
    function OpportunitiesComponent(opService, common) {
        this.opService = opService;
        this.common = common;
    }
    OpportunitiesComponent.prototype.ngOnDestroy = function () {
        if (this.opSubscription) {
            this.opSubscription.unsubscribe();
        }
    };
    OpportunitiesComponent.prototype.ngOnInit = function () {
        // this.opService.sendInit({});
        // // this.common.showloader = fa;
        // this.opSubscription = this.opService.getInit().subscribe(
        //     (msg: any)  => {
        //           this.common.showloader = false;
        //           console.log("sdasdasdasdasd", msg);
        //           this.opportunitie = msg['opportunities'];
        //      }
        //   );
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], OpportunitiesComponent.prototype, "opportunitie", void 0);
    OpportunitiesComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-opportunities',
            template: __webpack_require__(/*! ./opportunities.component.html */ "./src/app/shared/components/opportunities/opportunities.component.html"),
            styles: [__webpack_require__(/*! ./opportunities.component.css */ "./src/app/shared/components/opportunities/opportunities.component.css")]
        }),
        __metadata("design:paramtypes", [_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__["OpportunitiesService"],
            _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__["CommonServiceService"]])
    ], OpportunitiesComponent);
    return OpportunitiesComponent;
}());



/***/ }),

/***/ "./src/app/shared/services/common/common-service.service.ts":
/*!******************************************************************!*\
  !*** ./src/app/shared/services/common/common-service.service.ts ***!
  \******************************************************************/
/*! exports provided: CommonServiceService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CommonServiceService", function() { return CommonServiceService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};

var CommonServiceService = /** @class */ (function () {
    function CommonServiceService() {
        this.showloader = false;
        this.showloader = false;
    }
    CommonServiceService.prototype.isEmpty = function (object) {
        // check empty variable
        if (!object) {
            return false;
        }
        // check empty array
        if (object instanceof Array) {
            return object.length > 0 ? false : true;
        }
        else if (object instanceof Object) {
            if (Object.keys(object).length) {
                return false;
            }
            else {
                return true;
            }
        }
        else {
            return true;
        }
    };
    CommonServiceService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [])
    ], CommonServiceService);
    return CommonServiceService;
}());



/***/ }),

/***/ "./src/app/shared/services/header-service/header.service.ts":
/*!******************************************************************!*\
  !*** ./src/app/shared/services/header-service/header.service.ts ***!
  \******************************************************************/
/*! exports provided: HeaderService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HeaderService", function() { return HeaderService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};


var HeaderService = /** @class */ (function () {
    function HeaderService(socket) {
        this.socket = socket;
    }
    // emit query to server
    HeaderService.prototype.sendQuery = function (query) {
        this.socket.emit("send_query", query);
    };
    HeaderService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], HeaderService);
    return HeaderService;
}());



/***/ }),

/***/ "./src/app/shared/services/opportunities-service/opportunities.service.ts":
/*!********************************************************************************!*\
  !*** ./src/app/shared/services/opportunities-service/opportunities.service.ts ***!
  \********************************************************************************/
/*! exports provided: OpportunitiesService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "OpportunitiesService", function() { return OpportunitiesService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var rxjs_operators__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! rxjs/operators */ "./node_modules/rxjs/_esm5/operators/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var OpportunitiesService = /** @class */ (function () {
    function OpportunitiesService(socket) {
        this.socket = socket;
    }
    OpportunitiesService.prototype.getInit = function () {
        return this.socket
            .fromEvent("initial_data")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    OpportunitiesService.prototype.sendInit = function (query) {
        this.socket.emit("initial_call", query);
    };
    OpportunitiesService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], OpportunitiesService);
    return OpportunitiesService;
}());



/***/ }),

/***/ "./src/app/shared/shared.module.ts":
/*!*****************************************!*\
  !*** ./src/app/shared/shared.module.ts ***!
  \*****************************************/
/*! exports provided: SharedModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "SharedModule", function() { return SharedModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_header_header_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/header/header.component */ "./src/app/shared/components/header/header.component.ts");
/* harmony import */ var _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./components/opportunities/opportunities.component */ "./src/app/shared/components/opportunities/opportunities.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};




var SharedModule = /** @class */ (function () {
    function SharedModule() {
    }
    SharedModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"]
            ],
            declarations: [_components_header_header_component__WEBPACK_IMPORTED_MODULE_2__["HeaderComponent"], _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__["OpportunitiesComponent"]],
            exports: [_components_header_header_component__WEBPACK_IMPORTED_MODULE_2__["HeaderComponent"], _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__["OpportunitiesComponent"]]
        })
    ], SharedModule);
    return SharedModule;
}());



/***/ }),

/***/ "./src/assets/images/asmi-logo.png":
/*!*****************************************!*\
  !*** ./src/assets/images/asmi-logo.png ***!
  \*****************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAHoAAAAoCAYAAAAxH+4YAAAAGXRFWHRTb2Z0d2FyZQBBZG9iZSBJbWFnZVJlYWR5ccllPAAAAyZpVFh0WE1MOmNvbS5hZG9iZS54bXAAAAAAADw/eHBhY2tldCBiZWdpbj0i77u/IiBpZD0iVzVNME1wQ2VoaUh6cmVTek5UY3prYzlkIj8+IDx4OnhtcG1ldGEgeG1sbnM6eD0iYWRvYmU6bnM6bWV0YS8iIHg6eG1wdGs9IkFkb2JlIFhNUCBDb3JlIDUuNi1jMTQyIDc5LjE2MDkyNCwgMjAxNy8wNy8xMy0wMTowNjozOSAgICAgICAgIj4gPHJkZjpSREYgeG1sbnM6cmRmPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5LzAyLzIyLXJkZi1zeW50YXgtbnMjIj4gPHJkZjpEZXNjcmlwdGlvbiByZGY6YWJvdXQ9IiIgeG1sbnM6eG1wPSJodHRwOi8vbnMuYWRvYmUuY29tL3hhcC8xLjAvIiB4bWxuczp4bXBNTT0iaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wL21tLyIgeG1sbnM6c3RSZWY9Imh0dHA6Ly9ucy5hZG9iZS5jb20veGFwLzEuMC9zVHlwZS9SZXNvdXJjZVJlZiMiIHhtcDpDcmVhdG9yVG9vbD0iQWRvYmUgUGhvdG9zaG9wIENDIDIwMTggKFdpbmRvd3MpIiB4bXBNTTpJbnN0YW5jZUlEPSJ4bXAuaWlkOjI2RDZFQ0I4QjRFOTExRTg5M0FBRTY2QUM5QTZCQTVFIiB4bXBNTTpEb2N1bWVudElEPSJ4bXAuZGlkOjI2RDZFQ0I5QjRFOTExRTg5M0FBRTY2QUM5QTZCQTVFIj4gPHhtcE1NOkRlcml2ZWRGcm9tIHN0UmVmOmluc3RhbmNlSUQ9InhtcC5paWQ6MjZENkVDQjZCNEU5MTFFODkzQUFFNjZBQzlBNkJBNUUiIHN0UmVmOmRvY3VtZW50SUQ9InhtcC5kaWQ6MjZENkVDQjdCNEU5MTFFODkzQUFFNjZBQzlBNkJBNUUiLz4gPC9yZGY6RGVzY3JpcHRpb24+IDwvcmRmOlJERj4gPC94OnhtcG1ldGE+IDw/eHBhY2tldCBlbmQ9InIiPz6AsJkfAAAP4ElEQVR42uxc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"

/***/ }),

/***/ "./src/environments/environment.ts":
/*!*****************************************!*\
  !*** ./src/environments/environment.ts ***!
  \*****************************************/
/*! exports provided: environment */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "environment", function() { return environment; });
// This file can be replaced during build by using the `fileReplacements` array.
// `ng build ---prod` replaces `environment.ts` with `environment.prod.ts`.
// The list of file replacements can be found in `angular.json`.
var environment = {
    production: false,
    ws_url: "http://192.168.1.186:8054"
};
/*
 * In development mode, to ignore zone related error stack frames such as
 * `zone.run`, `zoneDelegate.invokeTask` for easier debugging, you can
 * import the following file, but please comment it out in production mode
 * because it will have performance impact when throw error
 */
// import 'zone.js/dist/zone-error';  // Included with Angular CLI.


/***/ }),

/***/ "./src/main.ts":
/*!*********************!*\
  !*** ./src/main.ts ***!
  \*********************/
/*! no exports provided */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_platform_browser_dynamic__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/platform-browser-dynamic */ "./node_modules/@angular/platform-browser-dynamic/fesm5/platform-browser-dynamic.js");
/* harmony import */ var _app_app_module__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./app/app.module */ "./src/app/app.module.ts");
/* harmony import */ var _environments_environment__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./environments/environment */ "./src/environments/environment.ts");




if (_environments_environment__WEBPACK_IMPORTED_MODULE_3__["environment"].production) {
    Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["enableProdMode"])();
}
Object(_angular_platform_browser_dynamic__WEBPACK_IMPORTED_MODULE_1__["platformBrowserDynamic"])().bootstrapModule(_app_app_module__WEBPACK_IMPORTED_MODULE_2__["AppModule"])
    .catch(function (err) { return console.log(err); });


/***/ }),

/***/ 0:
/*!***************************!*\
  !*** multi ./src/main.ts ***!
  \***************************/
/*! no static exports found */
/***/ (function(module, exports, __webpack_require__) {

module.exports = __webpack_require__(/*! /home/light1/tata/web/ui/src/main.ts */"./src/main.ts");


/***/ }),

/***/ 1:
/*!********************!*\
  !*** ws (ignored) ***!
  \********************/
/*! no static exports found */
/***/ (function(module, exports) {

/* (ignored) */

/***/ })

},[[0,"runtime","vendor"]]]);
//# sourceMappingURL=main.js.map