import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'strReplace'
})
export class StrReplacePipe implements PipeTransform {

  transform(value: any, replace: any, replaceWith:  any): any {
    if (value)
      return value.replace(new RegExp(replace, 'g'), replaceWith);
    else 
      return null
  }

}
