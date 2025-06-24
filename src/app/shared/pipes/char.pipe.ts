import { Pipe, PipeTransform } from '@angular/core';

@Pipe({ name: 'char' })

export class CharPipe implements PipeTransform {
  transform(value: any, args?: any): any {
    if(value.length < args) {
      return value;
    } else {
      return value.substring(0, args) + '...';
    }
  }
}